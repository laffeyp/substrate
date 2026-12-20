---
id: 465
status: pending
phase: 5
pass_kind: finish
---

# Sprint 465 — a held run is started in named steps

*Committed in substrate-ui.*

## scope

`RunTable.start` names its steps: hold the run, refuse it while the app stops, start its thread, tell the caller. How a run ended is worked out from its events by functions of their own. A held run's `runtime` has its type, and `topology` names a `Topology`.

## prerequisites

- 386, 408, 449 (change `run_table.py`)
- 453 (the callers hand over a `SessionTopology`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `topologies/session/build_and_review_runs/run_table.py`, as card 449 leaves it
- `topologies/session/turn_execution/threads.py`, `RunInFlight` and `stop_in_flight`
- `topologies/session/events.py`, `TopologyRunStarted` and `TopologyRunEnded`
- `tests/orchestration/session_runs/test_callers_hold.py`
- `tests/orchestration/stopping/test_runs_in_their_windows.py`

## signal contract

### Emits

- none; no tag of the trace and no kind of the record changes

### Consumes

- the files under `context_files`

### Invariants

- Every method of `RunTable` keeps its name, the order of its parameters and what it gives. `ctx` keeps its name; no caller gives another by name.
- `_run_on_thread` stays a static method of two arguments, and `_runs` keeps its shape: three tests hold them.
- A run is in the table before the stop is asked about, and leaves it when refused.

## artifact contract

### Files created

- none

### Files modified

- `topologies/session/build_and_review_runs/run_table.py`

### Edits

**`topologies/session/build_and_review_runs/run_table.py`**. Its docstring stays as card 449 leaves it. The rest of the file, from `from __future__ import annotations` to the end. New:

```python
from __future__ import annotations

import asyncio
import threading
from collections.abc import Callable, Coroutine
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import msgspec

from substrate import (
    Initial,
    RunResult,
    Runtime,
    Topology,
    describe_error,
    read_record,
    replay,
)
from substrate_tools.tool import ToolContext
from topologies.session.turn_execution.runtime_setup import SESSION_PREDICATE_BUDGET_US
from topologies.session.session_inputs.input_producer import SESSION_INPUT
from topologies.session.session_records.run_lineage.run_record import ParentLink
from topologies.session.turn_execution.threads import QUIT_CALLER
from topologies.session.turn_execution.threads import QUIT_CAUSE
from topologies.session.turn_execution.threads import RunInFlight
from topologies.session.turn_execution.threads import stop_in_flight
from topologies.session.turn_execution.threads import wait_all_set
from topologies.session.events import ReportWritten
from topologies.session.events import SessionEnded
from topologies.session.events import SessionEndRequested
from topologies.session.events import ToolCall
from topologies.session.events import TopologyRunEnded
from topologies.session.events import TopologyRunStarted
from topologies.session.events import RunSession
from topologies.session.session_vocabulary.kinds import RunOutcome
from topologies.session.session_vocabulary.kinds import SessionEndReason

type RunBody = Callable[[Runtime], Coroutine[Any, Any, RunResult]]


@dataclass
class HeldRun:
    parent: ParentLink
    run_id: str
    name: str
    sessions: list[RunSession]
    record_root: Path
    loop: asyncio.AbstractEventLoop | None = None
    runtime: Runtime | None = None
    task: asyncio.Task[RunResult] | None = None
    done: threading.Event = field(default_factory=threading.Event)
    error: str = ""
    reported: bool = False


def _seq_of_the_call(record_root: Path, call_id: str) -> int:
    seqs = [
        int(event["seq"])
        for event in read_record(record_root)
        if event.get("kind") == ToolCall.__name__
        and (event.get("payload") or {}).get("call_id") == call_id
    ]
    return seqs[-1] if seqs else -1


def _tell_the_caller(held: HeldRun, ctx: ToolContext | None) -> None:
    if ctx is None or ctx.runtime is None or ctx.record_root is None:
        return
    started = TopologyRunStarted(
        run_id=held.run_id,
        topology=held.name,
        call_seq=_seq_of_the_call(Path(ctx.record_root), ctx.call_id),
        sessions=held.sessions,
    )
    ctx.runtime.loop.call_soon_threadsafe(
        ctx.runtime.start_producer, Initial(SESSION_INPUT, started)
    )


def _ask_to_end(held: HeldRun) -> None:
    if held.done.is_set() or held.loop is None or held.runtime is None or held.loop.is_closed():
        return
    request = SessionEndRequested(
        session_id=held.sessions[0].session_id, source=SessionEndReason.CALLER_STOP
    )
    try:
        held.loop.call_soon_threadsafe(held.runtime.start_producer, Initial(SESSION_INPUT, request))
    except RuntimeError:
        pass


def _events_if_readable(record_root: Path) -> list[dict[str, Any]]:
    try:
        return list(read_record(record_root, resolve_blobs=True))
    except Exception:  # noqa: BLE001 — an unreadable record is a failed run
        return []


def _was_stopped(events: list[dict[str, Any]]) -> bool:
    return any(
        event.get("kind") == SessionEnded.__name__
        and (event.get("payload") or {}).get("reason") == SessionEndReason.CALLER_STOP
        for event in events
    )


def _end_of(held: HeldRun) -> TopologyRunEnded:
    events = _events_if_readable(held.record_root)
    written = [event for event in events if event.get("kind") == ReportWritten.__name__]
    if not written:
        outcome = RunOutcome.STOPPED if _was_stopped(events) else RunOutcome.FAILED
        return TopologyRunEnded(held.run_id, held.name, outcome, report_seq=None, report=None)
    report = msgspec.convert(written[-1]["payload"], ReportWritten)
    return TopologyRunEnded(
        held.run_id, held.name, report.outcome, report_seq=int(written[-1]["seq"]), report=report
    )


class RunTable:
    def __init__(self, refuse_while_stopping: Callable[[], None] | None = None) -> None:
        self._refuse_while_stopping = refuse_while_stopping
        self._runs: dict[ParentLink, dict[str, HeldRun]] = {}
        self._lock = threading.Lock()

    def start(
        self,
        parent: ParentLink,
        run_id: str,
        name: str,
        sessions: list[RunSession],
        topology: Topology,
        record_root: Path,
        ctx: ToolContext | None = None,
    ) -> HeldRun:
        held = HeldRun(parent, run_id, name, sessions, Path(record_root))
        self._hold(held)
        self._refuse_or_leave(held)
        self._run_on_thread(held, lambda runtime: runtime.run(topology, name=name))
        _tell_the_caller(held, ctx)
        return held

    def _hold(self, held: HeldRun) -> None:
        with self._lock:
            runs = self._runs.setdefault(held.parent, {})
            if held.run_id in runs:
                raise ValueError(
                    f"session {held.parent.session_id!r} already holds a run {held.run_id!r}"
                )
            runs[held.run_id] = held

    def _refuse_or_leave(self, held: HeldRun) -> None:
        if self._refuse_while_stopping is None:
            return
        try:
            self._refuse_while_stopping()
        except BaseException:
            held.done.set()
            with self._lock:
                self._runs[held.parent].pop(held.run_id, None)
            raise

    @staticmethod
    def _run_on_thread(held: HeldRun, body: RunBody) -> None:
        ready = threading.Event()
        held.done.clear()

        def worker() -> None:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            runtime = Runtime(held.record_root, budget_us=SESSION_PREDICATE_BUDGET_US)
            task = loop.create_task(body(runtime))
            held.loop, held.runtime, held.task = loop, runtime, task
            ready.set()
            try:
                loop.run_until_complete(task)
            except BaseException as exc:  # noqa: BLE001 — carried to the caller as the run's failure
                held.error = describe_error(exc)
            finally:
                loop.close()
                held.done.set()

        threading.Thread(target=worker, name=f"run-{held.run_id}", daemon=True).start()
        ready.wait(5.0)

    def _get(self, parent: ParentLink, run_id: str) -> HeldRun:
        with self._lock:
            held = self._runs.get(parent, {}).get(run_id)
        if held is None:
            raise KeyError(f"session {parent.session_id!r} holds no run {run_id!r}")
        return held

    def _held_by(self, parent: ParentLink) -> list[HeldRun]:
        with self._lock:
            return list(self._runs.get(parent, {}).values())

    def running(self, parent: ParentLink, run_id: str) -> bool:
        return not self._get(parent, run_id).done.is_set()

    def stop(self, parent: ParentLink, run_id: str) -> None:
        _ask_to_end(self._get(parent, run_id))

    def events(
        self, parent: ParentLink, run_id: str, from_seq: int = 0, limit: int = 50
    ) -> list[dict[str, Any]]:
        held = self._get(parent, run_id)
        out: list[dict[str, Any]] = []
        for env in read_record(held.record_root, resolve_blobs=True):
            if int(env["seq"]) < from_seq:
                continue
            out.append({"seq": env["seq"], "kind": env["kind"], "payload": env.get("payload")})
            if len(out) >= limit:
                break
        return out

    def replay(self, parent: ParentLink, run_id: str) -> dict[str, Any]:
        held = self._get(parent, run_id)
        result = replay(held.record_root, "2")
        return {
            "frame_count": result.frame_count,
            "complete": result.complete,
            "decisions_verified": result.decisions_verified,
            "mismatches": [m.seq for m in result.mismatches],
        }

    def stop_runs_of(self, parent: ParentLink) -> int:
        going_on = [held for held in self._held_by(parent) if not held.done.is_set()]
        for held in going_on:
            _ask_to_end(held)
        return len(going_on)

    def in_flight(self) -> bool:
        return bool(self._unfinished())

    def stop_every_run(self, limit_seconds: float) -> None:
        flying = self._unfinished()
        for held in flying:
            _ask_to_end(held)
        if wait_all_set([held.done for held in flying], limit_seconds / 2):
            return
        stop_in_flight(
            lambda: [
                RunInFlight(held.loop, held.task, held.runtime, held.done)
                for held in self._unfinished()
            ],
            cause=QUIT_CAUSE,
            caller=QUIT_CALLER,
            grace_seconds=limit_seconds / 4,
        )

    def _unfinished(self) -> list[HeldRun]:
        with self._lock:
            return [
                held
                for runs in self._runs.values()
                for held in runs.values()
                if not held.done.is_set()
            ]

    def listing(self, parent: ParentLink) -> list[dict[str, Any]]:
        return [self._row(held) for held in self._held_by(parent)]

    @staticmethod
    def _row(held: HeldRun) -> dict[str, Any]:
        has_ended = held.done.is_set()
        return {
            "run_id": held.run_id,
            "topology": held.name,
            "sessions": [msgspec.to_builtins(session) for session in held.sessions],
            "running": not has_ended,
            "outcome": _end_of(held).outcome.value if has_ended else None,
        }

    def drain_ended(self, parent: ParentLink) -> list[TopologyRunEnded]:
        ended = [held for held in self._held_by(parent) if held.done.is_set() and not held.reported]
        for held in ended:
            held.reported = True
        return [_end_of(held) for held in ended]


__all__ = [
    "HeldRun",
    "RunTable",
]
```

### Content assertions

- `sh -c '! grep -nE "factory: |runtime: Any|_caller_call_seq|def _ended" topologies/session/build_and_review_runs/run_table.py'`

### Command exit codes

- `uv run --project . ruff check topologies/session/build_and_review_runs` returns 0
- `uv run --project . ruff format --check topologies/session/build_and_review_runs` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select ANN401,FBT001,SLF001,D100,D400 topologies/session/build_and_review_runs/run_table.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check topologies/session/build_and_review_runs/run_table.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/session_runs tests/orchestration/stopping tests/orchestration/test_modules_import_alone.py tests/test_quit_stops_runs.py tests/test_run_routes_182.py -k "not real_model" -q -p no:cacheprovider` returns 0

## observation contract

One answer differs, under "notes": a run that ends while it is being listed. `test_callers_hold.py` starts, stops, steps through, replays and lists runs, and reads the start on the caller's record. `test_runs_in_their_windows.py` stops a run held back at each step of `start`. `test_run_routes_182.py` reads the listing over HTTP.

## rules

- 14: `start` names its steps; each answers for one.
- 15: what reads only the events of a run is a function beside the table.
- 16: `runtime` and `task` have their types. The topology was kept on the held run and read by nobody; it goes.
- 17: `factory` held a topology, and `topology` its name. Each has its own word.

## done criteria

`start` reads as its four steps.

## notes

`HeldRun` is the module's older `@dataclass` and stays until the annotations come out.

A row of the listing asks once whether its run has ended. It asked twice, and a run that ended between the two was listed as ended with no outcome. Now it is listed as running, or as ended with its outcome.

`Runtime.run` stays, for the reason card 447 gives.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One file, one concept.
