---
id: 450
status: pending
phase: 5
pass_kind: functional
---

# Sprint 450 — an event is live once it is on the record

*Committed in substrate-ui.*

## scope

`EventAppender` hands its event to `SESSION_INPUT`, by `append_input` at rest and by `Runtime.start_producer` in a running turn. It answers `live` only when the event is on the record. When the turn ends without it, it writes at rest. One call writes the event once or not at all.

## prerequisites

- 429 (changes the imports of `append.py` and its tests)
- 443 (the session declares `SESSION_INPUT`)
- 447 (a later turn begins from the same Producer)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/FORM-substrate-ui.md`, "Input from outside"
- `topologies/session/session_inputs/append.py`, as card 429 leaves it
- `topologies/session/session_records/record_tail.py`
- `../substrate/src/substrate/topology/at_rest.py`
- `../substrate/src/substrate/record/record_reader.py`, `read_range` and `read_last_envelope`
- `daemon/workspace/routes_write.py`, `_append_file_written`
- `tests/orchestration/registry/test_append_event.py`

## signal contract

### Emits

- none from this module. `FILE_WRITTEN` of the trace keeps its fields and their values

### Consumes

- the files under `context_files`

### Invariants

- `append_event` answers `{"written": "at_rest", "seq": <the event's>}` or `{"written": "live", "seq": None}`.
- It refuses with `RecordNotAtRestError`, `TornRecordOnResumeError`, `KeyError` and `TimeoutError` in the cases of today, with their texts.
- The turn lock is held while the record is written at rest, and at no other time.
- After a save at rest the session is `parked`.

## artifact contract

### Files created

- none

### Files modified

- `topologies/session/session_inputs/append.py`
- `tests/orchestration/registry/test_append_event.py`
- `WORKING_AGREEMENT.md`, one row

### Edits

1. **`topologies/session/session_inputs/append.py`**, the whole file below its two license lines. New:

```python
"""An event from outside on a session's record: written at rest under the turn lock, or started in
the live run, with the wait between the two. A start the run has not begun when the wait ends is
cancelled, and one that has begun is followed until its event is on the record or the turn is over,
so one call writes the event once or not at all."""

from __future__ import annotations

import asyncio
import concurrent.futures
import time
from pathlib import Path
from typing import Any

from substrate import (
    CRCMismatchError,
    Initial,
    RecordGapError,
    Runtime,
    append_input,
    read_last_envelope,
    read_range,
)
from topologies.session.session_inputs.input_producer import SESSION_INPUT
from topologies.session.session_inputs.input_producer import SessionInput
from topologies.session.session_management.session_catalog.catalog import SessionCatalog
from topologies.session.session_management.session_catalog.manifest import SessionStatus
from topologies.session.session_records.record_tail import RECORD_IO_ERRORS
from topologies.session.session_records.record_tail import tail_seq
from topologies.session.turn_execution.dispatcher import refuse_torn_record
from topologies.session.turn_execution.handles import RunningTurns
from topologies.session.turn_execution.handles import TurnHandle
from topologies.session.turn_execution.queue import TurnQueue

LIVE_ANSWER_SECONDS = 1.0
LOCK_RETRY_SECONDS = 0.05
RECORD_RETRY_SECONDS = 0.01


def _start(
    runtime: Runtime, event: SessionInput, answer: concurrent.futures.Future[str | None]
) -> None:
    if not answer.set_running_or_notify_cancel():
        return
    try:
        is_running = runtime.is_running()
        started = runtime.start_producer(Initial(SESSION_INPUT, event)) if is_running else None
        answer.set_result(started)
    except Exception as exc:  # noqa: BLE001 — carried to the thread that asked
        answer.set_exception(exc)


def _started_instance(
    runtime: Runtime, loop: asyncio.AbstractEventLoop, event: SessionInput
) -> str | None:
    answer: concurrent.futures.Future[str | None] = concurrent.futures.Future()
    try:
        loop.call_soon_threadsafe(_start, runtime, event, answer)
    except RuntimeError:
        return None
    try:
        return answer.result(timeout=LIVE_ANSWER_SECONDS)
    except concurrent.futures.TimeoutError:
        return None if answer.cancel() else answer.result()


def _has_its_event(record_root: Path, after: int, instance: str) -> bool:
    last = read_last_envelope(record_root)
    if last is None:
        return False
    written = read_range(record_root, after + 1, int(last["seq"]))
    return any((event["producer"] or {}).get("instance") == instance for event in written)


class EventAppender:
    def __init__(
        self, catalog: SessionCatalog, turn_queue: TurnQueue, running_turns: RunningTurns
    ) -> None:
        self._catalog = catalog
        self._turn_queue = turn_queue
        self._running_turns = running_turns

    def append_event(
        self, session_id: str, event: SessionInput, *, timeout_seconds: float = 30.0
    ) -> dict[str, Any]:
        manifest = self._catalog.get(session_id)
        if manifest is None:
            raise KeyError(f"unknown session_id {session_id!r}")
        record_root = Path(manifest.record_root)
        turn_lock = self._turn_queue.lock_for(session_id)
        deadline = time.monotonic() + timeout_seconds
        while True:
            if turn_lock.acquire(blocking=False):
                try:
                    return self._write_at_rest(session_id, record_root, event)
                finally:
                    turn_lock.release()
            if self._is_written_live(session_id, record_root, event):
                return {"written": "live", "seq": None}
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise TimeoutError(
                    f"append_event({session_id!r}): no running turn and the per-session lock "
                    f"not acquired within {timeout_seconds}s"
                )
            if turn_lock.acquire(timeout=min(LOCK_RETRY_SECONDS, remaining)):
                turn_lock.release()

    def _write_at_rest(
        self, session_id: str, record_root: Path, event: SessionInput
    ) -> dict[str, Any]:
        try:
            seq = append_input(record_root, Initial(SESSION_INPUT, event))
        except (RecordGapError, CRCMismatchError) as exc:
            raise refuse_torn_record(self._catalog, session_id, record_root, exc) from exc
        self._catalog.update(session_id, status=SessionStatus.PARKED)
        return {"written": "at_rest", "seq": seq}

    def _is_written_live(self, session_id: str, record_root: Path, event: SessionInput) -> bool:
        handle = self._running_turns.get(session_id)
        if handle is None or handle.runtime is None or handle.loop is None:
            return False
        after = tail_seq(record_root)
        instance = _started_instance(handle.runtime, handle.loop, event)
        if instance is None:
            return False
        return self._reaches_the_record(session_id, handle, record_root, after, instance)

    def _reaches_the_record(
        self, session_id: str, handle: TurnHandle, record_root: Path, after: int, instance: str
    ) -> bool:
        while True:
            is_turn_over = self._running_turns.get(session_id) is not handle
            try:
                if _has_its_event(record_root, after, instance):
                    return True
            except RECORD_IO_ERRORS:
                if is_turn_over:
                    raise
            if is_turn_over:
                return False
            time.sleep(RECORD_RETRY_SECONDS)
```

2. **`tests/orchestration/registry/test_append_event.py`**. Below its license lines, where the file has no docstring, and its imports. Old:

```python

from __future__ import annotations

import asyncio
import threading
import time
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

from substrate import Decision, RecordNotAtRestError, read_record
```

New:

```python
"""Tests where an event from outside lands on a session's record: at rest, live, once or never."""

from __future__ import annotations

import asyncio
import threading
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest

from substrate import Decision, RecordNotAtRestError, Runtime, read_record
```

Below the import of `SessionStatus`. Old:

```python
from topologies.session.session_management.session_catalog.manifest import SessionStatus
```

New:

```python
from topologies.session.session_management.session_catalog.manifest import SessionStatus
from topologies.session.turn_execution.handles import TurnHandle
```

In `test_between_turns_the_edit_is_appended_and_the_session_stays_parked`. Old:

```python
    assert envs[out["seq"]]["kind"] == "FileWritten"
```

New:

```python
    assert envs[out["seq"]]["kind"] == "FileWritten"
    assert envs[out["seq"]]["producer"]["kind"] == "session_input"
```

In `test_an_edit_on_an_ended_session_reaches_the_record_as_the_next_run`. Old:

```python
    assert [e["kind"] for e in added] == [
        "substrate.RunStarted",
        "FileWritten",
        "substrate.TerminationMatched",
    ]
```

New:

```python
    assert [e["kind"] for e in added] == [
        "substrate.RunStarted",
        "substrate.TriggerFired",
        "substrate.ProducerStarted",
        "FileWritten",
        "substrate.ProducerCompleted",
        "substrate.TerminationMatched",
    ]
    assert added[0]["payload"]["topology"] == previous_run["payload"]["topology"]
```

Old:

```python
    assert out == {"written": "at_rest", "seq": added[1]["seq"]}
    assert added[1]["payload"] == {
```

New:

```python
    assert out == {"written": "at_rest", "seq": added[3]["seq"]}
    assert added[3]["payload"] == {
```

Old:

```python
    assert added[2]["payload"]["decision"] == Decision.PAUSE_AWAIT_INPUT.value
```

New:

```python
    assert added[-1]["payload"]["decision"] == Decision.PAUSE_AWAIT_INPUT.value
```

In `test_during_a_turn_the_edit_goes_through_the_live_run`. Old:

```python
    assert envs[edit]["producer"] is None
```

New:

```python
    assert envs[edit]["producer"]["kind"] == "session_input"
```

Everything from `class _RecordingRuntime:` to the end of the file goes. New:

```python
class _BlocksTheLoop(DeterministicResponder):
    respond = arespond_respond_to

    def __init__(self, seconds: float) -> None:
        super().__init__(seed=0)
        self.has_begun = threading.Event()
        self._seconds = seconds

    async def arespond(self, prompt: str) -> str:
        if "HOLD" in prompt:
            self.has_begun.set()
            time.sleep(self._seconds)
        return self._canned(prompt)


def _while_the_loop_is_blocked(
    tmp_path: Path, seconds: float, act: Callable[[Sessions, str], None]
) -> list[dict[str, Any]]:
    responder = _BlocksTheLoop(seconds)
    reg = _registry(tmp_path, responder)
    session_id = _create(reg, tmp_path)
    _turn(reg, session_id, "first")
    turn = threading.Thread(target=lambda: _turn(reg, session_id, "HOLD second"))
    turn.start()
    try:
        assert responder.has_begun.wait(30)
        act(reg, session_id)
    finally:
        turn.join(60)
    record_root = Path(reg.catalog.get(session_id).record_root)
    return [event for event in read_record(record_root) if event["kind"] == "FileWritten"]


def test_an_edit_made_while_the_loop_is_busy_is_written_once(tmp_path: Path) -> None:
    answers: list[dict[str, Any]] = []

    written = _while_the_loop_is_blocked(
        tmp_path,
        2.4,
        lambda reg, session_id: answers.append(reg.appender.append_event(session_id, _EDIT)),
    )

    assert [answer["written"] for answer in answers] in (["live"], ["at_rest"])
    assert [event["payload"]["path"] for event in written] == ["a.py"]


def test_an_edit_the_caller_gave_up_on_is_never_written(tmp_path: Path) -> None:
    def give_up(reg: Sessions, session_id: str) -> None:
        with pytest.raises(TimeoutError):
            reg.appender.append_event(session_id, _EDIT, timeout_seconds=0.3)

    assert _while_the_loop_is_blocked(tmp_path, 2.4, give_up) == []


class _PausesFirst(Runtime):
    def __init__(self, record_root: Path, end_the_turn: Callable[[], None]) -> None:
        super().__init__(record_root)
        self._end_the_turn = end_the_turn

    def is_running(self) -> bool:
        return True

    def start_producer(self, _initial: object) -> str:
        self._end_the_turn()
        return "01M000000000000000000NEVER"


def test_an_edit_whose_turn_pauses_first_is_written_at_rest(tmp_path: Path) -> None:
    reg = _registry(tmp_path, DeterministicResponder(seed=0))
    session_id = _create(reg, tmp_path)
    _, record_root = _turn(reg, session_id, "first")
    turn_lock = reg.turn_queue.lock_for(session_id)

    def end_the_turn() -> None:
        reg.running_turns.leave(session_id)
        turn_lock.release()

    loop = asyncio.new_event_loop()
    handle = TurnHandle()
    handle.loop, handle.runtime = loop, _PausesFirst(record_root, end_the_turn)
    worker = threading.Thread(target=loop.run_forever)
    worker.start()
    turn_lock.acquire()
    reg.running_turns.enter(session_id, handle)
    try:
        answer = reg.appender.append_event(session_id, _EDIT)
    finally:
        loop.call_soon_threadsafe(loop.stop)
        worker.join(10)
        loop.close()

    (written,) = [event for event in read_record(record_root) if event["kind"] == "FileWritten"]
    assert answer == {"written": "at_rest", "seq": written["seq"]}
```

3. **`WORKING_AGREEMENT.md`**, the row of `EventAppender`. Old:

```
written at rest under the session's turn lock (refused when the record's last run ended with `RunFinalised`; O-18 changes that), or injected into the running turn through its loop, retried until the lock frees or the timeout.
```

New:

```
written at rest under the session's turn lock, or started in the running turn through its loop, retried until the lock frees or the timeout. Hides that `live` is answered once the event is on the record, and that a turn that pauses first leaves the event to be written at rest, so one call writes it once or not at all.
```

In the same row. Old:

```
Writes the record's external events, through `append_at_rest` and `inject_event`; holds no other state. |
```

New:

```
Writes events from outside through `SESSION_INPUT`, by `append_input` and `Runtime.start_producer`; holds no other state. |
```

### Content assertions

- `sh -c '! git grep -nE "inject_event|append_at_rest" -- topologies daemon launch command_line ":(exclude)topologies/session/prompt_assembly/interrupt_fragment.py"'`

### Command exit codes

- `uv run --project . ruff check topologies/session/session_inputs tests/orchestration/registry` returns 0
- `uv run --project . ruff format --check topologies/session/session_inputs tests/orchestration/registry` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select ANN401,FBT001,SLF001,BLE001,D100,D400 topologies/session/session_inputs/append.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check topologies/session/session_inputs/append.py tests/orchestration/registry/test_append_event.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/registry/test_append_event.py tests/orchestration/turns/test_turn_input.py tests/orchestration/test_modules_import_alone.py tests/test_file_written_route.py tests/test_file_routes_write.py tests/test_workspace_write_387.py tests/test_damage_inside_a_record.py -q -p no:cacheprovider` returns 0

## observation contract

Seven cases on a record: refused with no record, written between turns, written into an ended session as the next run, written live, written once past a busy loop, never written after the caller gave up, and written at rest when the turn paused first. The routes of a save are driven over HTTP by three tests.

On the record, a save at rest adds the start of `session_input`, the event, its end and the pause again.

## rules

- 12: `append_input`, `read_range` and `tail_seq` exist; nothing is written for what they do.
- 14: starting, following and writing at rest are each one function.
- 16: `SessionInput` says which events this takes.
- 19: what the disk refuses for a moment is tried again while the run goes on; once the turn is over it is raised, because a guess could write the event twice.
- 21: the tests of the busy loop block a real one. The last stands in for a `Runtime` that pauses at the moment nothing else can bring about.

## done criteria

A save answered `live` is on the record.

## notes

A start that comes too late to be written live leaves one of two things, as two probes showed. Started just before the event that pauses the run, the Producer leaves nothing on the record. Started while the loop is busy with the last events of the turn, it is processed in one batch with them: its `TriggerFired` is on the record, and holds the whole edit, and no event of the Producer follows. `_has_its_event` looks for an event that the instance itself wrote, which a `TriggerFired` is not, so either way the save is then written at rest and `FileWritten` stands once. `test_an_edit_made_while_the_loop_is_busy_is_written_once` makes the second case.

A start that has begun is followed without a limit, as the answer of `inject_event` was awaited. It ends with the event, or with the turn: when the turn leaves `RunningTurns`, its run has stopped writing. A limit here would let the caller hear "not written" of an event that is then written.

The read goes from the tail of the record back to where it stood before the start, so it does not grow with the record.

Tests that replaced a `Runtime` by a recorder of calls go: they named `inject_event` (C12). The two behaviors they held are held by the tests with the same names.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One module and its test, one concept.
