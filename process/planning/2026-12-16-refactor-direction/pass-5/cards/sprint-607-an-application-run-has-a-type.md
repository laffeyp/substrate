---
id: 607
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 607 — an application run has a type

*Committed in substrate-ui.*

## scope

`backend/applications/one_shot_runs.py` keeps each run as an `ApplicationRun`, where it kept a dict of up to nine keys. What an awaited run leaves for its caller is an object with one lock, so that a failure is told to the caller or to the fault callback. `start` names its steps.

## prerequisites

- 604 (the signature of `start`), 605 (the types of a spec), 606
- 425, 581 (the errors)

## context_files

- `../standards/python-form.md`, rules 14, 15, 16, 19 and 20
- `../sdd-kit-3/AGENTS.md`
- `backend/applications/one_shot_runs.py`
- `backend/applications/builders.py`, `catalog.py`, `pair_coding.py`
- `topologies/session/turn_execution/threads.py`, `RunInFlight` and `stop_in_flight`
- `tests/orchestration/applications/test_one_shot_runs_report.py`, `tests/orchestration/stopping/test_runs_in_their_windows.py`, `tests/test_server.py`, `tests/test_server_topology_status_225d.py`, `tests/test_runs_clear_during_start.py`

## signal contract

### Emits

- none — behavior-preserving. `APPLICATION_RUN_STARTED`, `APPLICATION_RUN_FINISHED` and `RUN_FAULTED` keep their order and their payloads.

### Consumes

- the files under `context_files`

### Invariants

- `RUN_FAULTED.where` is still `_run_background` for a run in the background and `work` for an awaited one: the two functions keep their names, because the trace holds them.
- A run is registered before the stop is asked, and leaves the table when it is refused. Its record folder is made after it is registered.
- An awaited run leaves the table, and its folder goes, before its outcome is told.
- A started run closes with one of `APPLICATION_RUN_FINISHED` and `RUN_FAULTED`, and the first is written before the run is closed.
- A run that has passed its limit goes on. A run the quit cancels is `incomplete`.
- `Runtime.run` stays: the thread of a run holds its `Runtime` while the run goes on, to stop it at the quit.

## artifact contract

### Files created

- none

### Files modified

- `backend/applications/one_shot_runs.py`
- `tests/orchestration/stopping/test_runs_in_their_windows.py`, `tests/test_server.py`, `tests/test_server_topology_status_225d.py`: the runs they register
- `scripts/dead_code_baseline.json`, one entry
- `WORKING_AGREEMENT.md`, one row

### Edits

1. **`backend/applications/one_shot_runs.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The one-shot application runs: start one on a worker thread or to its end, start a composite of
two sessions, read a run's status from its record, say whether it is live, forget the old."""

from __future__ import annotations

import asyncio
import shutil
import tempfile
import threading
import time
import traceback
import uuid
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any, NamedTuple, Protocol

from substrate import (
    RUN_FINALISED,
    RunResult,
    RunStatus,
    Runtime,
    Topology,
    describe_error,
    read_record,
)

from backend.applications.builders import APP_BUILDERS, validate_topology_inputs
from backend.applications.catalog import ApplicationRuns, ApplicationSpec
from backend.applications.pair_coding import COMPOSITE_APP_BUILDERS
from topologies.session.exceptions import (
    BuilderFailedError,
    MissingInputError,
    NoBuilderError,
    SessionApplicationError,
    StoppingError,
    UnknownApplicationError,
    UnknownRunError,
)
from topologies.session.model_drivers.responders import Responders
from topologies.session.session_management import state_folders
from topologies.session.session_records import record_tail
from topologies.session.turn_execution.runtime_setup import SESSION_PREDICATE_BUDGET_US
from topologies.session.turn_execution.threads import (
    QUIT_CALLER,
    QUIT_CAUSE,
    RunInFlight,
    stop_in_flight,
)

_LINGER_SECONDS = 3600.0
_RUNNING = "running"
_UNFINALISED = "the run ended without finalising its record"


class StartReport(Protocol):
    def __call__(self, run_id: str, application: str, *, awaited: bool) -> None: ...


@dataclass(frozen=True)
class StartedRun:
    run_id: str
    record_root: Path
    status: str
    application: str
    final_seq: int | None


@dataclass(frozen=True)
class StartedComposite:
    application: str
    builder_session_id: str
    reviewer_session_id: str
    builder_record: str
    reviewer_record: str

    def answer(self) -> dict[str, Any]:
        return {
            "application": self.application,
            "builder_session_id": self.builder_session_id,
            "reviewer_session_id": self.reviewer_session_id,
            "builder_record": self.builder_record,
            "reviewer_record": self.reviewer_record,
        }


@dataclass(frozen=True)
class RunReport:
    run_id: str
    status: str
    record_root: Path
    elapsed_seconds: float
    output: Any

    def answer(self, application: str) -> dict[str, Any]:
        return {
            "run_id": self.run_id,
            "status": self.status,
            "record_root": str(self.record_root),
            "elapsed_seconds": self.elapsed_seconds,
            "application": application,
            **({"output": self.output} if self.output is not None else {}),
        }


class ApplicationRun:
    def __init__(
        self,
        run_id: str,
        application: str,
        record_root: Path,
        *,
        started_at: float,
        awaited: bool = False,
    ) -> None:
        self.run_id = run_id
        self.application = application
        self.record_root = record_root
        self.started_at = started_at
        self.awaited = awaited
        self.status: RunStatus | None = None
        self.error = _UNFINALISED
        self._done = threading.Event()
        self._loop: asyncio.AbstractEventLoop | None = None
        self._task: asyncio.Task[Any] | None = None
        self._runtime: Runtime | None = None

    def attach(self, runtime: Runtime) -> None:
        self._runtime = runtime

    def enter(self, loop: asyncio.AbstractEventLoop, task: asyncio.Task[Any] | None) -> None:
        self._loop = loop
        self._task = task

    def finish(self, status: RunStatus) -> None:
        self.status = status

    def fail(self, error: str) -> None:
        self.error = error

    def close(self) -> None:
        self._done.set()

    def is_live(self) -> bool:
        return not self._done.is_set()

    def in_flight(self) -> RunInFlight:
        return RunInFlight(self._loop, self._task, self._runtime, self._done)


class _AwaitedOutcome:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._outcome: RunResult | Exception | None = None
        self._caller_left = False

    def settle(self, outcome: RunResult | Exception) -> bool:
        with self._lock:
            self._outcome = outcome
            return self._caller_left

    def take(self) -> RunResult:
        with self._lock:
            outcome = self._outcome
            if outcome is None:
                self._caller_left = True
                raise TimeoutError("timed out")
        if isinstance(outcome, Exception):
            raise outcome
        return outcome


class _RecordEnd(NamedTuple):
    status: str
    is_final: bool
    output: Any


def _record_end(record_root: Path) -> _RecordEnd:
    if not record_root.exists():
        return _RecordEnd(_RUNNING, False, None)
    try:
        envelopes = list(read_record(record_root, resolve_blobs=True))
    except Exception:  # noqa: BLE001 — a record that cannot be read is a failed run
        return _RecordEnd(RunStatus.FAILED, True, None)
    if not envelopes or envelopes[-1].get("kind") != RUN_FINALISED:
        return _RecordEnd(_RUNNING, False, None)
    ending = envelopes[-1].get("payload") or {}
    if ending.get("reason"):
        error = {"error": ending.get("error") or ending["reason"]}
        return _RecordEnd(RunStatus.FAILED, True, error)
    return _RecordEnd(RunStatus.FINALISED, True, _last_output(envelopes))


def _last_output(envelopes: list[dict[str, Any]]) -> Any:  # noqa: ANN401 — any event's payload
    for envelope in reversed(envelopes):
        if not str(envelope.get("kind", "")).startswith("substrate."):
            return envelope.get("payload")
    return None


def _with_defaults(spec: ApplicationSpec, inputs: dict[str, Any]) -> dict[str, Any]:
    resolved: dict[str, Any] = {}
    for field_name, field_spec in spec.inputs_schema.items():
        if field_name in inputs:
            resolved[field_name] = inputs[field_name]
        elif isinstance(field_spec, dict) and "default" in field_spec:
            resolved[field_name] = field_spec["default"]
    return resolved


class OneShotRuns:
    def __init__(
        self,
        applications: Callable[[], Mapping[str, ApplicationSpec]],
        responders: Responders,
        catalog: Callable[[], Any],
        on_fault: Callable[[str, BaseException, str], None],
        on_started: StartReport,
        on_finished: Callable[[str, str, str, int], None],
        refuse_while_stopping: Callable[[], None] | None = None,
    ) -> None:
        self._applications = applications
        self._responders = responders
        self._catalog = catalog
        self._on_fault = on_fault
        self._on_started = on_started
        self._on_finished = on_finished
        self._refuse_while_stopping = refuse_while_stopping
        self._runs: dict[str, ApplicationRun] = {}

    def is_composite(self, name: str) -> bool:
        return self._spec(name).runs is ApplicationRuns.SESSION_COMPOSITE

    def start(
        self,
        name: str,
        inputs: dict[str, Any],
        *,
        await_completion: bool,
        timeout_seconds: float | None = None,
    ) -> StartedRun:
        resolved = self._resolved(self._spec(name), inputs)
        if name not in APP_BUILDERS:
            raise NoBuilderError(name)
        folder = Path(tempfile.mkdtemp(prefix=f"substrate-{name}-"))
        topology = self._build(name, resolved, folder)
        run = self._admit(name, folder, awaited=await_completion)
        self._on_started(run.run_id, name, awaited=await_completion)
        if await_completion:
            return self._run_to_end(run, topology, folder, timeout_seconds)
        return self._run_in_background(run, topology, folder)

    def start_composite(self, name: str, inputs: dict[str, Any]) -> StartedComposite:
        self._refuse_if_stopping()
        resolved = self._resolved(self._spec(name), inputs)
        builder = COMPOSITE_APP_BUILDERS.get(name)
        if builder is None:
            raise NoBuilderError(name, composite=True)
        try:
            builder_manifest, reviewer_manifest = builder(self._catalog(), resolved)
        except Exception as error:
            raise BuilderFailedError(describe_error(error)) from error
        return StartedComposite(
            application=name,
            builder_session_id=builder_manifest.session_id,
            reviewer_session_id=reviewer_manifest.session_id,
            builder_record=builder_manifest.record_root,
            reviewer_record=reviewer_manifest.record_root,
        )

    def status(self, run_id: str) -> RunReport:
        run = self._runs.get(run_id)
        if run is None or run.awaited:
            raise UnknownRunError(run_id)
        status, is_final, output = _record_end(run.record_root)
        if not is_final and not run.is_live():
            if run.status is not None:
                status = run.status
            else:
                status, output = RunStatus.FAILED, {"error": run.error}
        return RunReport(
            run_id=run_id,
            status=status,
            record_root=run.record_root,
            elapsed_seconds=time.time() - run.started_at,
            output=output,
        )

    def register(self, run: ApplicationRun) -> None:
        self._runs[run.run_id] = run

    def is_live(self, run_id: str) -> bool:
        run = self._runs.get(run_id)
        return run is not None and run.is_live()

    def in_flight(self) -> bool:
        return bool(self._unfinished())

    def stop_every_run(self, limit_seconds: float) -> None:
        stop_in_flight(
            self._unfinished,
            cause=QUIT_CAUSE,
            caller=QUIT_CALLER,
            grace_seconds=limit_seconds / 2,
        )

    def _unfinished(self) -> list[RunInFlight]:
        return [run.in_flight() for run in list(self._runs.values()) if run.is_live()]

    def _refuse_if_stopping(self) -> None:
        if self._refuse_while_stopping is not None:
            self._refuse_while_stopping()

    def _spec(self, name: str) -> ApplicationSpec:
        spec = self._applications().get(name)
        if spec is None:
            raise UnknownApplicationError(name)
        if spec.runs is ApplicationRuns.SESSION:
            raise SessionApplicationError(name)
        return spec

    def _resolved(self, spec: ApplicationSpec, inputs: dict[str, Any]) -> dict[str, Any]:
        missing = validate_topology_inputs(spec, inputs)
        if missing:
            raise MissingInputError(missing)
        return _with_defaults(spec, inputs)

    def _build(self, name: str, inputs: dict[str, Any], folder: Path) -> Topology:
        try:
            return APP_BUILDERS[name](self._responders, inputs, folder)
        except Exception as error:
            shutil.rmtree(folder, ignore_errors=True)
            raise BuilderFailedError(describe_error(error)) from error

    def _admit(self, name: str, folder: Path, *, awaited: bool) -> ApplicationRun:
        run_id = f"s_topo_{uuid.uuid4().hex[:20]}"
        record_root = state_folders.runs_dir() / f"{run_id}.record"
        run = ApplicationRun(run_id, name, record_root, started_at=time.time(), awaited=awaited)
        self.register(run)
        try:
            self._refuse_if_stopping()
            record_root.mkdir(parents=True, exist_ok=True)
            self._forget_finished()
        except BaseException:
            run.close()
            self._runs.pop(run_id, None)
            shutil.rmtree(folder, ignore_errors=True)
            raise
        return run

    def _run_to_end(
        self,
        run: ApplicationRun,
        topology: Topology,
        folder: Path,
        timeout_seconds: float | None,
    ) -> StartedRun:
        awaited = _AwaitedOutcome()

        def work() -> None:
            outcome: RunResult | Exception
            try:
                outcome = self._execute(run, topology)
            except Exception as error:  # noqa: BLE001 — the caller or the fault callback is told
                outcome = error
            finally:
                self._runs.pop(run.run_id, None)
                shutil.rmtree(folder, ignore_errors=True)
            caller_left = awaited.settle(outcome)
            if not isinstance(outcome, Exception) or isinstance(outcome, StoppingError):
                return
            if caller_left:
                self._on_fault(run.run_id, outcome, work.__name__)
            else:
                self._report_finished(run, RunStatus.FAILED)

        if timeout_seconds is None:
            work()
        else:
            worker = threading.Thread(target=work, daemon=True)
            worker.start()
            worker.join(timeout_seconds)
        status = awaited.take().status
        final_seq = record_tail.tail_seq(run.record_root)
        return StartedRun(run.run_id, run.record_root, status, run.application, final_seq)

    def _run_in_background(
        self, run: ApplicationRun, topology: Topology, folder: Path
    ) -> StartedRun:
        def _run_background() -> None:
            try:
                self._execute(run, topology)
            except StoppingError:
                return
            except Exception as error:  # noqa: BLE001 — nobody waits; the fault callback is told
                traceback.print_exc()
                self._on_fault(run.run_id, error, _run_background.__name__)
            finally:
                shutil.rmtree(folder, ignore_errors=True)

        threading.Thread(target=_run_background, daemon=True).start()
        return StartedRun(run.run_id, run.record_root, _RUNNING, run.application, None)

    def _execute(self, run: ApplicationRun, topology: Topology) -> RunResult:
        try:
            runtime = Runtime(run.record_root, budget_us=SESSION_PREDICATE_BUDGET_US)
            run.attach(runtime)
            result = asyncio.run(self._drive(run, runtime, topology))
            run.finish(result.status)
            self._report_finished(run, result.status)
            return result
        except asyncio.CancelledError:
            run.fail(str(StoppingError()))
            self._report_finished(run, RunStatus.INCOMPLETE)
            raise StoppingError from None
        except Exception as error:
            run.fail(describe_error(error))
            raise
        finally:
            run.close()

    def _report_finished(self, run: ApplicationRun, status: RunStatus) -> None:
        elapsed_ms = int((time.time() - run.started_at) * 1000)
        self._on_finished(run.run_id, run.application, status, elapsed_ms)

    @staticmethod
    async def _drive(run: ApplicationRun, runtime: Runtime, topology: Topology) -> RunResult:
        run.enter(asyncio.get_running_loop(), asyncio.current_task())
        return await runtime.run(topology, name=run.application)

    def _forget_finished(self) -> None:
        now = time.time()
        for run_id, run in list(self._runs.items()):
            if not run.is_live() and now - run.started_at > _LINGER_SECONDS:
                self._runs.pop(run_id, None)
```

2. **`tests/orchestration/stopping/test_runs_in_their_windows.py`**. Old:

```python
from backend.applications.one_shot_runs import OneShotRuns
```

New:

```python
from backend.applications.one_shot_runs import ApplicationRun, OneShotRuns
```

In `test_a_registered_run_is_live_until_its_done_event_is_set_and_is_not_forgotten_before`. Old:

```python
    done = threading.Event()
    runs.register(
        "s_topo_registered",
        {
            "record_root": tmp_path / "registered.record",
            "started_at": 0.0,
            "application": "best_of_n_verified",
            "done": done,
        },
    )
```

New:

```python
    registered = ApplicationRun(
        "s_topo_registered",
        "best_of_n_verified",
        tmp_path / "registered.record",
        started_at=0.0,
    )
    runs.register(registered)
```

Old:

```python
        done.set()
```

New:

```python
        registered.close()
```

3. **`tests/test_server.py`**. Its imports gain, below the last line that imports from the app at the top of the file:

```python
from backend.applications.one_shot_runs import ApplicationRun  # noqa: E402
```

In `test_run_graph_reports_server_authoritative_liveness`. Old:

```python
    release, finished = threading.Event(), threading.Event()
    writer = threading.Thread(target=lambda: (release.wait(), finished.set()), daemon=True)
    writer.start()
    app.one_shot_runs.register(
        name, {"done": finished, "started_at": 0.0, "record_root": done["record_root"]}
    )
```

New:

```python
    release = threading.Event()
    run = ApplicationRun(
        name, "best_of_n_verified", Path(done["record_root"]), started_at=0.0
    )
    writer = threading.Thread(target=lambda: (release.wait(), run.close()), daemon=True)
    writer.start()
    app.one_shot_runs.register(run)
```

4. **`tests/test_server_topology_status_225d.py`**. Its imports gain `from backend.applications.one_shot_runs import ApplicationRun` and `from substrate import RunStatus`, with the mark the imports beside them carry.

In `test_a_run_whose_worker_died_reports_failed_not_running`. Old:

```python
    dead = threading.Event()
    dead.set()
    app.one_shot_runs.register(
        "r_dead",
        {
            "record_root": tmp_path / "never-written",
            "done": dead,
            "started_at": time.time(),
            "application": "research_sweep",
            "error": "RuntimeError: boom",
        },
    )
```

New:

```python
    never_written = tmp_path / "never-written"
    dead = ApplicationRun("r_dead", "research_sweep", never_written, started_at=time.time())
    dead.fail("RuntimeError: boom")
    dead.close()
    app.one_shot_runs.register(dead)
```

Old:

```python
    paused = threading.Event()
    paused.set()
    app.one_shot_runs.register(
        "r_paused",
        {
            "record_root": tmp_path / "never-written",
            "done": paused,
            "started_at": time.time(),
            "application": "research_sweep",
            "result_status": "paused",
        },
    )
```

New:

```python
    paused = ApplicationRun("r_paused", "research_sweep", never_written, started_at=time.time())
    paused.finish(RunStatus.PAUSED)
    paused.close()
    app.one_shot_runs.register(paused)
```

If `threading` has no other use in the file, its import goes; ruff says so (`F401`).

5. **`scripts/dead_code_baseline.json`**. The entry goes:

```json
    {
      "file": "backend/applications/catalog.py",
      "kind": "unused variable",
      "symbol": "SESSION_COMPOSITE",
      "note": "moved unchanged from substrate, where no dead-code check ran"
    },
```

6. **`WORKING_AGREEMENT.md`**, the row of the one-shot runs. Old:

```
`status(run_id)`, `register`, `is_live`,
```

New:

```
`status(run_id)`, `register(run)` with an `ApplicationRun`, `is_live`,
```

7. `uv run --project . ruff format backend/applications/one_shot_runs.py tests/orchestration/stopping/test_runs_in_their_windows.py tests/test_server.py tests/test_server_topology_status_225d.py`

### Content assertions

- `sh -c '! grep -nE "handle|box\[|\.get\(\"(loop|task|runtime|awaited|error)\"" backend/applications/one_shot_runs.py'`
- No line outside the run writes its state: `sh -c '! grep -nE "(run|registered|dead|paused)\.(_?(loop|task|runtime|done)|status|error)( = |\.set\()" backend/applications/one_shot_runs.py tests/orchestration/stopping/test_runs_in_their_windows.py tests/test_server.py tests/test_server_topology_status_225d.py'`
- `sh -c 'test "$(grep -c "@dataclass" backend/applications/one_shot_runs.py)" -eq 3'`
- `grep -q "def work() -> None:" backend/applications/one_shot_runs.py`
- `grep -q "def _run_background() -> None:" backend/applications/one_shot_runs.py`

### Command exit codes

- `uv run --project . ruff check backend/applications tests/orchestration/stopping tests/test_server.py tests/test_server_topology_status_225d.py` returns 0
- `uv run --project . ruff format --check backend/applications tests/orchestration/stopping tests/test_server.py tests/test_server_topology_status_225d.py` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,ANN401,N801,N802,N806,E722,BLE001,S110,B904 backend/applications/one_shot_runs.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check backend/applications/one_shot_runs.py` returns 0
- `uv run --project . mypy server.py backend topologies command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_complexity.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/applications tests/orchestration/stopping tests/orchestration/session/test_session_owners.py tests/orchestration/tools/test_run_topology.py tests/orchestration/tools/test_substrate_tool_arguments.py tests/test_server.py tests/test_server_faults.py tests/test_runs_clear_during_start.py tests/test_run_routes_182.py tests/test_server_topology_run_225a.py tests/test_server_topology_status_225d.py tests/test_pair_coding_composite_225c.py tests/test_quit_stops_runs.py tests/orchestration/test_modules_import_alone.py -q -p no:cacheprovider` returns 0

## observation contract

`test_server_topology_run_225a.py` and `test_server_topology_status_225d.py` read the answers of a served backend. `test_server_faults.py` reads `RUN_FAULTED` and its `where` from the trace. `test_quit_stops_runs.py` quits a real server with runs in flight.

## rules

- 14: `start` calls its steps: resolve, build, admit, report, run.
- 15: `ApplicationRun` is whole once it is made and changes by its own methods: `attach`, `enter`, `finish`, `fail`, `close`. `_AwaitedOutcome` alone knows that an outcome and a caller that has left meet under one lock.
- 16: known fields make a class.
- 19: each broad `except` says who is told.
- 20: a background run has an owner: the table holds it, and the stop waits until it is closed.

## done criteria

No run is a dict, and every answer, trace line and wait is the one of today.

## notes

The three `@dataclass` results stay as they are: they come out after pass 6 (direction 27). The new types are written without one.

Two codes have a `noqa` with its reason. The payload of an event can be anything the application declares, so `_last_output` returns `Any`.

`catalog` is still a callable that gives `Any`. Before the sessions are installed it gives `None`, and a composite started then is refused with the builder's error, as today.

`deterministic` runs of the tests put a builder that gives `None` in the table. `ApplicationRun` and `_execute` do not look at the topology, so those stand-ins still work.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One module and the tests that register a run, one concept.
