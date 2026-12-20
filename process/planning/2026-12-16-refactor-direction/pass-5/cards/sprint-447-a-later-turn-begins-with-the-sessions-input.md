---
id: 447
status: pending
phase: 5
pass_kind: functional
---

# Sprint 447 — a later turn begins with the session's input

*Committed in substrate-ui.*

## scope

`TurnDispatcher` begins a later turn with `Runtime.resume_with(topology, Initial(SESSION_INPUT, event))`, so the message, or the request to end, has its Producer on the record. `turn_sync` is cut into named steps.

## prerequisites

- 429 (leaves the `dispatcher.py` this card replaces, and the row of `WORKING_AGREEMENT.md`)
- 442, 443 (the Triggers ask whose end it is; the session declares `SESSION_INPUT`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/FORM-substrate-ui.md`, "Input from outside"
- `topologies/session/turn_execution/dispatcher.py`, as card 429 leaves it
- `topologies/session/turn_execution/threads.py`
- `topologies/session/session_inputs/input_producer.py`
- `../substrate/src/substrate/topology/runtime.py`, `resume_with`
- `tests/orchestration/turns/test_dispatcher.py`

## signal contract

### Emits

- none; no tag of the trace changes. On the record, a later `UserMessage` or `SessionEndRequested` comes from `session_input`, with the `TriggerFired`, `ProducerStarted` and `ProducerCompleted` of that Producer around it

### Consumes

- the files under `context_files`

### Invariants

- The order of a turn's steps stays: the lock, the manifest read again, the refusal while stopping, the event, the state of the record, the topology, the status `running`.
- Every error keeps its class and its text, and every status flips when it does today.
- A first turn runs as before, on `Runtime.run`.
- `threads.run_on_worker` is called through its module, because a test plants a fault there.

## artifact contract

### Files created

- `tests/orchestration/turns/test_turn_input.py`

### Files modified

- `topologies/session/turn_execution/dispatcher.py`
- `scripts/complexity_baseline.json`, one entry goes
- `WORKING_AGREEMENT.md`, one row

### Edits

1. **`topologies/session/turn_execution/dispatcher.py`**, the whole file below its two license lines. New:

```python
"""A turn on a session: first turn or later, the torn-record refusal, the status flips and the
topology factory."""

from __future__ import annotations

import asyncio
from collections.abc import Callable, Coroutine, Iterator
from contextlib import contextmanager
from pathlib import Path
from typing import Any

from substrate import (
    CRCMismatchError,
    Initial,
    RecordGapError,
    RunResult,
    RunStatus,
    Runtime,
    Topology,
)
from topologies.session.session_inputs.input_producer import SESSION_INPUT
from topologies.session.session_management.session_catalog.catalog import SessionCatalog
from topologies.session.session_management.session_catalog.end_callbacks import EndCallbacks
from topologies.session.session_management.session_catalog.manifest import SessionManifest
from topologies.session.session_management.session_catalog.manifest import SessionStatus
from topologies.session.session_management.session_catalog.record_status import record_state
from topologies.session.session_management.session_catalog.record_status import scan_record_status
from topologies.session.turn_execution import threads
from topologies.session.turn_execution.exceptions import (
    FreshSessionRequiresUserMessageError,
    SessionBusyError,
    SessionEndedMidTurnError,
    TornRecordOnResumeError,
)
from topologies.session.turn_execution.handles import RunningTurns
from topologies.session.turn_execution.handles import TurnHandle
from topologies.session.turn_execution.handles import record_root_key
from topologies.session.turn_execution.queue import TurnQueue
from topologies.session.events import SessionEndRequested
from topologies.session.events import UserMessage
from topologies.session.session_vocabulary.kinds import CONTINUED_SLASH_SOURCE

STATUS_AFTER_A_RUN = {
    RunStatus.FINALISED: SessionStatus.ENDED,
    RunStatus.FAILED: SessionStatus.INTERRUPTED,
}

type TurnEvent = UserMessage | SessionEndRequested
type TurnEventBuilder = Callable[[SessionManifest, Path], TurnEvent]
type SessionTopologyFactory = Callable[[SessionManifest, UserMessage | None], Topology]


def refuse_torn_record(
    catalog: SessionCatalog, session_id: str, record_root: Path, cause: BaseException
) -> TornRecordOnResumeError:
    catalog.update(session_id, status=SessionStatus.INTERRUPTED)
    return TornRecordOnResumeError(session_id, record_root, cause)


def _first_message(session_id: str, event: TurnEvent) -> UserMessage:
    if not isinstance(event, UserMessage):
        raise FreshSessionRequiresUserMessageError(
            f"session {session_id!r} has no record yet; the first-turn "
            f"resume event must be a UserMessage (got "
            f"{type(event).__name__!r})"
        )
    return event


def _run(topology: Topology) -> Callable[[Runtime], Coroutine[Any, Any, RunResult]]:
    return lambda runtime: runtime.run(topology, name="session")


def _resume(
    topology: Topology, event: TurnEvent
) -> Callable[[Runtime], Coroutine[Any, Any, RunResult]]:
    return lambda runtime: runtime.resume_with(topology, Initial(SESSION_INPUT, event))


class TurnDispatcher:
    def __init__(
        self,
        *,
        catalog: SessionCatalog,
        end_callbacks: EndCallbacks,
        running_turns: RunningTurns,
        turn_queue: TurnQueue,
        session_topology_factory: SessionTopologyFactory | None,
        on_pending_interrupt: Callable[[str, Runtime, asyncio.AbstractEventLoop, str], object],
        refuse_while_stopping: Callable[[], None] | None = None,
    ) -> None:
        self._catalog = catalog
        self._end_callbacks = end_callbacks
        self._running_turns = running_turns
        self._turn_queue = turn_queue
        self._session_topology_factory = session_topology_factory
        self._on_pending_interrupt = on_pending_interrupt
        self._refuse_while_stopping = refuse_while_stopping

    def turn_sync(
        self,
        session_id: str,
        resume_event: TurnEvent | None = None,
        *,
        timeout_seconds: float | None = None,
        resume_event_builder: TurnEventBuilder | None = None,
        lock_timeout_seconds: float | None = None,
    ) -> tuple[SessionManifest, Path]:
        topology_of = self._session_topology_factory
        if topology_of is None:
            raise RuntimeError(
                "TurnDispatcher.turn_sync: no session_topology_factory was injected at "
                "construction. Daemon (substrate-ui/server.py) supplies one at boot; "
                "tests must pass one to Sessions(...) explicitly."
            )
        if self._catalog.get(session_id) is None:
            raise KeyError(f"unknown session_id {session_id!r}")
        with self._turn_lock(session_id, lock_timeout_seconds):
            manifest = self._manifest_under_the_lock(session_id)
            self._refuse_unless_ending(resume_event)
            record_root = Path(manifest.record_root)
            event = self._event_of(manifest, record_root, resume_event, resume_event_builder)
            if self._is_fresh(session_id, record_root):
                start, verb = _run(topology_of(manifest, _first_message(session_id, event))), "run"
            else:
                start, verb = _resume(topology_of(manifest, None), event), "resume"
            status = self._run_turn(session_id, record_root, start, verb, timeout_seconds)
            return self._settle(session_id, event, status), record_root

    @contextmanager
    def _turn_lock(self, session_id: str, timeout_seconds: float | None) -> Iterator[None]:
        lock = self._turn_queue.lock_for(session_id)
        if not lock.acquire(timeout=-1 if timeout_seconds is None else timeout_seconds):
            raise SessionBusyError(
                f"session {session_id!r}: another turn held its lock past {timeout_seconds}s"
            )
        try:
            yield
        finally:
            lock.release()

    def _manifest_under_the_lock(self, session_id: str) -> SessionManifest:
        manifest = self._catalog.get(session_id)
        if manifest is None:
            raise SessionEndedMidTurnError(
                f"session {session_id!r} vanished before the turn started"
            )
        return manifest

    def _refuse_unless_ending(self, resume_event: TurnEvent | None) -> None:
        if self._refuse_while_stopping is not None and not isinstance(
            resume_event, SessionEndRequested
        ):
            self._refuse_while_stopping()

    def _event_of(
        self,
        manifest: SessionManifest,
        record_root: Path,
        resume_event: TurnEvent | None,
        builder: TurnEventBuilder | None,
    ) -> TurnEvent:
        if builder is None:
            if resume_event is None:
                raise ValueError("turn_sync: pass either resume_event or resume_event_builder")
            return resume_event
        try:
            return builder(manifest, record_root)
        except (RecordGapError, CRCMismatchError) as exc:
            raise refuse_torn_record(self._catalog, manifest.session_id, record_root, exc) from exc

    def _is_fresh(self, session_id: str, record_root: Path) -> bool:
        state, torn_cause = record_state(record_root)
        if state == "torn":
            if torn_cause is None:
                raise RuntimeError("record_state reported a torn record without its cause")
            raise refuse_torn_record(self._catalog, session_id, record_root, torn_cause)
        return state == "empty"

    def _run_turn(
        self,
        session_id: str,
        record_root: Path,
        start: Callable[[Runtime], Coroutine[Any, Any, RunResult]],
        verb: str,
        timeout_seconds: float | None,
    ) -> SessionStatus:
        self._catalog.update(session_id, status=SessionStatus.RUNNING)
        handle = TurnHandle()
        handle.record_root_key = record_root_key(record_root)
        self._running_turns.enter(session_id, handle)
        try:
            result: RunResult = threads.run_on_worker(
                start,
                record_root,
                verb=verb,
                timeout_seconds=timeout_seconds,
                handle_out=handle,
                on_pending_interrupt=self._on_pending_interrupt,
            )
        except (RecordGapError, CRCMismatchError) as exc:
            raise refuse_torn_record(self._catalog, session_id, record_root, exc) from exc
        except BaseException:
            self._forget_the_turn(session_id, record_root)
            raise
        finally:
            self._running_turns.leave(session_id)
        return STATUS_AFTER_A_RUN.get(result.status, SessionStatus.PARKED)

    def _forget_the_turn(self, session_id: str, record_root: Path) -> None:
        self._turn_queue.discard_turn_index(session_id)
        try:
            self._catalog.update(session_id, status=scan_record_status(record_root))
        except Exception:  # noqa: BLE001, S110 — the error that broke the turn is the one to raise
            pass

    def _settle(self, session_id: str, event: TurnEvent, status: SessionStatus) -> SessionManifest:
        updated = self._catalog.update(session_id, status=status)
        if isinstance(event, UserMessage) and event.slash_source != CONTINUED_SLASH_SOURCE:
            self._turn_queue.advance_turn_index(session_id)
        if status == SessionStatus.ENDED:
            self._end_callbacks.run(session_id, "its session ended")
        return updated
```

2. **`tests/orchestration/turns/test_turn_input.py`**, new:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that what begins a turn comes from the session's input, and starts what it should."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from substrate import PRODUCER_STARTED, read_record
from substrate_language_models.deterministic_responder import DeterministicResponder
from support.registry_build import build_registry, run_turn
from topologies.session.events import FileWritten, SessionEndRequested, UserMessage
from topologies.session.session_management.session_catalog.manifest import SessionStatus
from topologies.session.session_management.sessions import Sessions

SESSION_ID = "s_00000000000004e7"


def _open_session(tmp_path: Path) -> tuple[Sessions, Path]:
    sessions = build_registry(tmp_path, DeterministicResponder(seed=0))
    manifest = sessions.catalog.create(
        session_id=SESSION_ID,
        name=None,
        driver="deterministic",
        workspace=str(tmp_path / "workspace"),
        workspace_shape="flat",
        bundle=None,
        seed="",
        make_repository=False,
    )
    return sessions, Path(manifest.record_root)


def _end(sessions: Sessions) -> SessionStatus:
    request = SessionEndRequested(session_id=SESSION_ID, source="test")
    ended, _record = sessions.dispatcher.turn_sync(SESSION_ID, request)
    return ended.status


def _producers_started(events: list[dict[str, Any]]) -> list[str]:
    return [
        event["payload"]["producer"]["kind"]
        for event in events
        if event["kind"] == PRODUCER_STARTED
    ]


def test_a_later_message_comes_from_the_sessions_input(tmp_path: Path) -> None:
    sessions, record = _open_session(tmp_path)

    run_turn(sessions, SESSION_ID, "first")
    run_turn(sessions, SESSION_ID, "second")

    messages = [event for event in read_record(record) if event["kind"] == UserMessage.__name__]
    assert [(event["payload"]["text"], event["producer"]["kind"]) for event in messages] == [
        ("first", "first_message"),
        ("second", "session_input"),
    ]


def test_a_later_message_starts_the_model_once(tmp_path: Path) -> None:
    sessions, record = _open_session(tmp_path)
    run_turn(sessions, SESSION_ID, "first")
    before = len(list(read_record(record)))

    run_turn(sessions, SESSION_ID, "second")

    started = _producers_started(list(read_record(record))[before:])
    assert started == ["session_input", "model", "return"]


def test_ending_a_session_a_save_had_opened_again_starts_no_model(tmp_path: Path) -> None:
    sessions, record = _open_session(tmp_path)
    run_turn(sessions, SESSION_ID, "first")
    _end(sessions)
    saved = FileWritten(path="a.py", old_text=None, new_text="x = 1\n", view="editor")
    sessions.appender.append_event(SESSION_ID, saved)
    before = len(list(read_record(record)))

    status = _end(sessions)

    assert status == SessionStatus.ENDED
    started = _producers_started(list(read_record(record))[before:])
    assert started == ["session_input", "session_end"]
```

3. **`scripts/complexity_baseline.json`**, the entry goes, with the comma that parts it from its neighbour:

```json
    {
      "path": "topologies/session/turn_execution/dispatcher.py",
      "function": "TurnDispatcher.turn_sync",
      "complexity": 17
    },
```

4. **`WORKING_AGREEMENT.md`**, the row of `TurnDispatcher`. Old:

```
Hides the first turn against a later one (`Runtime.run` on an empty record, `Runtime.resume` on any other),
```

New:

```
Hides the first turn against a later one (`Runtime.run` on an empty record; on any other `Runtime.resume_with`, whose event comes from `SESSION_INPUT`),
```

### Content assertions

- `sh -c '! grep -nE "resume_event=effective|runtime\.resume\(|getattr" topologies/session/turn_execution/dispatcher.py'`

### Command exit codes

- `uv run --project . ruff check topologies/session/turn_execution tests/orchestration/turns` returns 0
- `uv run --project . ruff format --check topologies/session/turn_execution tests/orchestration/turns` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select ANN401,FBT001,SLF001,BLE001,S110,D100,D400,PLC0415 topologies/session/turn_execution/dispatcher.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check topologies/session/turn_execution/dispatcher.py tests/orchestration/turns/test_turn_input.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_complexity.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/turns tests/orchestration/registry tests/orchestration/session_ending tests/orchestration/stopping tests/orchestration/delegation tests/orchestration/inputs tests/orchestration/session/test_interrupt_during_bootstrap.py tests/orchestration/session/test_turn_failure_state.py tests/orchestration/test_modules_import_alone.py tests/test_server_session_turn.py tests/test_server_session_end.py tests/test_server_session_interrupt.py tests/test_server_session_patch_per_turn.py tests/test_server_agent_compat.py tests/test_session_registry_first_turn_uses_run.py tests/test_quit_queued_turn_699.py tests/test_damage_inside_a_record.py -k "not real_model" -q -p no:cacheprovider` returns 0

## observation contract

On the record of a second turn, in this order: `TriggerFired` and `ProducerStarted` of `session_input`, the `UserMessage`, the start of the model, `ProducerCompleted` of `session_input`. The third new test makes the case in which the end of the input Producer started a model: a session is ended, a save opens its record again, and it is ended again.

In the window, the Stream view names `session_input` beside a later message where it said `runtime`, and the lane of small Producers holds a short mark for it.

## rules

- 12: `Initial` and `resume_with` are substrate's; `_turn_lock` is one `contextmanager` where a `try` ran through the whole method.
- 14: `turn_sync` names the steps, and each step does one.
- 16: the two events that begin a turn have a type, and the status after a run is a table.
- 19: an error that breaks a turn is raised after the status is put right.

## done criteria

Every event that begins a later turn has the Producer `session_input` on the record.

## notes

A message that cannot be recorded ends the run as `failed` both ways. `Runtime.resume` raised inside the run, which ended with `kernel_error`; `resume_with` records `InputBuildFailed`, and the run ends as stuck. The session is `interrupted` after either.

The input of a Producer is recorded in its `TriggerFired`, so the text of a later message stands twice on the record. Past 16 KiB both are the same blob, because a blob is named for what it holds.

The Producer that a message starts now has the input's instance as its `parent`, where it had none. `interrupted_producer` in the answer of an interrupt shows it.

`Runtime.run` is called for the first turn, because this thread needs the `Runtime` while the run goes on: to cancel, to start the input, to stop it at the quit. Substrate has no other form for it, and the deck reports it.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One module and its test, with the baseline entry it loses: one concept.
