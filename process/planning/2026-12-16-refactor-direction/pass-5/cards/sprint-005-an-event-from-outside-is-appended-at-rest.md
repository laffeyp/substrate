---
id: 005
status: pending
phase: 5
pass_kind: functional
---

# Sprint 005 — an event from outside is appended to a record at rest

## scope

`src/substrate/topology/at_rest.py` holds `append_input(record_root, initial) -> int`. It takes an `Initial` of an input Producer and writes that Producer's start, its event and its end to a record no run is writing, then states the pause again. It returns the `seq` of the event.

## prerequisites

- 001 (puts `RecordNotAtRestError` in `record/exceptions.py`)
- 003 (writes `prepare_outside_start`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "The target tree" and "The core"
- `src/substrate/runtime/external_event.py`, whose `append_at_rest` this replaces
- `src/substrate/topology/run_start.py`, as card 003 leaves it
- `src/substrate/bus/resolution.py`
- `src/substrate/record/locking.py`
- `src/substrate/record/record_writer.py`
- `tests/runtime/test_append_at_rest.py`

## signal contract

### Emits

- `substrate.TriggerFired`, `substrate.ProducerStarted`, `substrate.ProducerCompleted`, `substrate.TerminationMatched`, and `substrate.RunStarted` after a finalised run; every kind is in the vocabulary

### Consumes

- the files under `context_files`

### Invariants

- Every refusal leaves the events of the record as they were.
- Nothing already on the record moves, and `seq` has no hole.
- `src/substrate/runtime/external_event.py` does not change and does not import the new module.

## artifact contract

### Files created

- `src/substrate/topology/at_rest.py`
- `tests/topology/test_at_rest.py`

### Files modified

- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, one line of the target tree (checklist F4)

### Edits

**`src/substrate/topology/at_rest.py`**, new:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Appends an event from outside to a record at rest, as an input Producer writes it in a run."""

from __future__ import annotations

import time
from collections.abc import Iterator
from contextlib import closing, contextmanager
from pathlib import Path
from typing import TYPE_CHECKING, Any

import msgspec
from ulid import ULID

from ..bus.resolution import Emission, ResolvedEvent, resolve, resolve_lifecycle
from ..event import Event
from ..event.kinds import RUN_FINALISED, RUN_STARTED, TERMINATION_MATCHED, VOCAB_VERSION
from ..event.lifecycle import ProducerCompleted, ProducerStarted, RunStarted, TerminationMatched
from ..record import locking
from ..record.exceptions import RecordNotAtRestError
from ..record.record_reader import hot_segment, recover_and_read, resolve_blob_payload
from ..record.record_writer import RecordWriter
from ..termination.policy import Decision
from .run_start import prepare_outside_start

if TYPE_CHECKING:
    from .topology import Initial


def append_input(record_root: Path | str, initial: Initial[Any]) -> int:
    root = Path(record_root)
    if not root.exists() or hot_segment(root) is None:
        raise RecordNotAtRestError(f"no record at {root}")
    with _locked(root):
        recorded = msgspec.convert(recover_and_read(root), list[Event])
        _refuse_unless_at_rest(recorded, root)
        with closing(RecordWriter(root, resume=True)) as record:
            return _append(record, recorded, initial)


@contextmanager
def _locked(root: Path) -> Iterator[None]:
    lock_fd = locking.acquire_lock(root, start_time=time.time())
    try:
        yield
    finally:
        locking.release_lock(lock_fd)


def _refuse_unless_at_rest(recorded: list[Event], root: Path) -> None:
    if not recorded:
        raise RecordNotAtRestError(f"the record at {root} has no frames")
    last = recorded[-1]
    if last.kind != RUN_FINALISED and not _is_pause(last):
        raise RecordNotAtRestError(
            f"the record at {root} ends with {last.kind!r}, neither a pause nor the end of a run"
        )


def _is_pause(event: Event) -> bool:
    return (
        event.kind == TERMINATION_MATCHED
        and event.payload.get("decision") == Decision.PAUSE_AWAIT_INPUT.value
    )


def _append(record: RecordWriter, recorded: list[Event], initial: Initial[Any]) -> int:
    start = prepare_outside_start(record, initial)
    producer = start.producer
    before = [
        *_opening_of_the_next_run(recorded, record.root),
        resolve_lifecycle(start.fired),
        resolve_lifecycle(ProducerStarted(producer=producer)),
    ]
    event = resolve({producer.kind: initial.producer}, record, Emission(producer, start.input))
    after = [
        resolve_lifecycle(ProducerCompleted(producer=producer)),
        _pause_to_restate(recorded, record.root),
    ]
    first_seq = recorded[-1].seq + 1
    for seq, resolved in enumerate([*before, event, *after], start=first_seq):
        record.append(resolved.recorded_event(seq, time.time()))
    return first_seq + len(before)


def _opening_of_the_next_run(recorded: list[Event], root: Path) -> list[ResolvedEvent]:
    if recorded[-1].kind != RUN_FINALISED:
        return []
    previous = _latest_run_started(recorded, root)
    opening = msgspec.structs.replace(
        previous,
        run_id=str(ULID()),
        previous_run_id=previous.run_id,
        config={**previous.config, "vocab_version": VOCAB_VERSION},
    )
    return [resolve_lifecycle(opening)]


def _pause_to_restate(recorded: list[Event], root: Path) -> ResolvedEvent:
    pause = next((event for event in reversed(recorded) if _is_pause(event)), None)
    if pause is None:
        policy = _latest_run_started(recorded, root).topology.policies[0]
        return resolve_lifecycle(
            TerminationMatched(policy=policy, decision=Decision.PAUSE_AWAIT_INPUT.value)
        )
    return resolve_lifecycle(msgspec.convert(pause.payload, TerminationMatched))


def _latest_run_started(recorded: list[Event], root: Path) -> RunStarted:
    latest = next(event for event in reversed(recorded) if event.kind == RUN_STARTED)
    return msgspec.convert(resolve_blob_payload(latest.payload, root), RunStarted)
```

**`tests/topology/test_at_rest.py`**, new:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests an event from outside appended to a record at rest, and what is refused."""

import asyncio
from contextlib import closing

import pytest
from msgspec import Struct

from substrate.event import Event
from substrate.event.kinds import (
    PRODUCER_COMPLETED,
    PRODUCER_EMITTED_INVALID,
    PRODUCER_STARTED,
    RUN_STARTED,
    TERMINATION_MATCHED,
    TRIGGER_FIRED,
    VOCAB_VERSION,
)
from substrate.exceptions import BusLockedError, RegistrationError
from substrate.producer.input_producer import input_producer
from substrate.producer.producer import Producer
from substrate.record.exceptions import RecordNotAtRestError
from substrate.record.record_reader import read_record
from substrate.record.record_writer import BLOB_THRESHOLD_BYTES, RecordWriter
from substrate.termination.policy import quiescence
from substrate.termination.recipes import any_of, pause_await_input
from substrate.topology.at_rest import append_input
from substrate.topology.topology import Initial, Topology


class Question(Struct, frozen=True):
    text: str


class Answer(Struct, frozen=True):
    text: str


class Note(Struct, frozen=True):
    text: str


class Stray(Struct, frozen=True):
    text: str


async def ask(_input):
    yield Question(text="Which port?")


def _is_waiting(context):
    return context.counts("Question") == 1 and context.counts("Answer") == 0


_ASKER = Producer(ask, (Question,))
_INPUTS = input_producer(Note, Answer)
_FINISHING = Topology(producers=(_ASKER, _INPUTS), initial=(Initial(_ASKER, None),))
_PAUSING = Topology(
    producers=(_ASKER, _INPUTS),
    initial=(Initial(_ASKER, None),),
    termination=any_of(pause_await_input(_is_waiting, "Answer"), quiescence()),
)


def _frames(root):
    return list(read_record(root))


async def _recorded(topology, root):
    await topology.run(root, persistent=True)
    return _frames(root)


async def test_after_a_pause_the_event_has_its_producer_and_the_pause_is_restated(tmp_path):
    before = await _recorded(_PAUSING, tmp_path)

    seq = append_input(tmp_path, Initial(_INPUTS, Note(text="saved a.py")))

    after = _frames(tmp_path)
    added = after[len(before) :]
    assert after[: len(before)] == before
    assert [frame["kind"] for frame in added] == [
        TRIGGER_FIRED,
        PRODUCER_STARTED,
        "Note",
        PRODUCER_COMPLETED,
        TERMINATION_MATCHED,
    ]
    assert after[seq]["payload"] == {"text": "saved a.py"}
    assert after[seq]["producer"]["kind"] == "input-note-answer"
    assert added[-1]["payload"] == before[-1]["payload"]


async def test_a_run_goes_on_from_a_record_appended_to(tmp_path):
    await _recorded(_PAUSING, tmp_path)
    append_input(tmp_path, Initial(_INPUTS, Note(text="one")))
    append_input(tmp_path, Initial(_INPUTS, Note(text="two")))

    result = await _PAUSING.resume(tmp_path, Initial(_INPUTS, Answer(text="8080")))

    frames = _frames(tmp_path)
    assert result.status == "finalised"
    assert [frame["seq"] for frame in frames] == list(range(len(frames)))
    texts = [frame["payload"]["text"] for frame in frames if frame["kind"] in ("Note", "Answer")]
    assert texts == ["one", "two", "8080"]


async def test_after_a_finalised_run_the_event_opens_the_next_one(tmp_path):
    before = await _recorded(_FINISHING, tmp_path)

    seq = append_input(tmp_path, Initial(_INPUTS, Note(text="after the end")))

    added = _frames(tmp_path)[len(before) :]
    started, previous = added[0]["payload"], before[0]["payload"]
    assert [added[0]["kind"], added[-1]["kind"]] == [RUN_STARTED, TERMINATION_MATCHED]
    assert started["previous_run_id"] == previous["run_id"] != started["run_id"]
    assert started["topology"] == previous["topology"]
    assert started["config"]["vocab_version"] == VOCAB_VERSION
    assert _frames(tmp_path)[seq]["kind"] == "Note"


async def test_the_run_an_event_opened_is_the_one_resumed(tmp_path):
    before = await _recorded(_FINISHING, tmp_path)
    append_input(tmp_path, Initial(_INPUTS, Note(text="between runs")))
    opened = _frames(tmp_path)[len(before)]["payload"]["run_id"]

    result = await _FINISHING.resume(tmp_path, Initial(_INPUTS, Answer(text="8080")))

    assert (result.status, result.run_id) == ("finalised", opened)


async def test_a_large_event_goes_to_the_blob_store(tmp_path):
    await _recorded(_PAUSING, tmp_path)
    text = "x" * (BLOB_THRESHOLD_BYTES + 1)

    seq = append_input(tmp_path, Initial(_INPUTS, Note(text=text)))

    assert "$blob" in _frames(tmp_path)[seq]["payload"]
    assert list(read_record(tmp_path, resolve_blobs=True))[seq]["payload"] == {"text": text}


async def test_an_event_its_producer_does_not_declare_is_recorded_as_invalid(tmp_path):
    await _recorded(_PAUSING, tmp_path)

    seq = append_input(tmp_path, Initial(_INPUTS, Stray(text="who?")))

    frame = _frames(tmp_path)[seq]
    assert (frame["kind"], frame["payload"]["reason"]) == (PRODUCER_EMITTED_INVALID, "unknown_kind")


def test_a_folder_with_no_record_is_refused(tmp_path):
    with pytest.raises(RecordNotAtRestError, match="no record"):
        append_input(tmp_path / "none", Initial(_INPUTS, Note(text="lost")))


async def test_a_record_that_ends_mid_run_is_refused(tmp_path):
    frames = await _recorded(_PAUSING, tmp_path)
    cut_off = Event(len(frames), "Question", "Question@1", None, 0.0, {"text": "And?"})
    with closing(RecordWriter(tmp_path, resume=True)) as record:
        record.append(cut_off)

    with pytest.raises(RecordNotAtRestError, match="ends with 'Question'"):
        append_input(tmp_path, Initial(_INPUTS, Note(text="too late")))


async def test_an_input_that_cannot_be_recorded_leaves_the_record_as_it_was(tmp_path):
    before = await _recorded(_PAUSING, tmp_path)

    with pytest.raises(RegistrationError, match="cannot be recorded"):
        append_input(tmp_path, Initial(_INPUTS, object()))

    assert _frames(tmp_path) == before


async def test_the_record_of_a_live_run_is_locked(tmp_path):
    has_begun, may_end = asyncio.Event(), asyncio.Event()

    async def wait(_input):
        has_begun.set()
        await may_end.wait()
        yield Question(text="Done?")

    async def append_while_it_runs():
        await has_begun.wait()
        with pytest.raises(BusLockedError):
            append_input(tmp_path, Initial(_INPUTS, Note(text="too soon")))
        may_end.set()

    waiter = Producer(wait, (Question,))
    topology = Topology(producers=(waiter,), initial=(Initial(waiter, None),))

    await asyncio.gather(topology.run(tmp_path, persistent=True), append_while_it_runs())

    assert "Note" not in [frame["kind"] for frame in _frames(tmp_path)]
```

**`FORM-substrate.md`**, in "The target tree", under `topology/`. Old:

```
  topology/
    __init__.py
    builder.py
```

New:

```
  topology/
    __init__.py
    at_rest.py
    builder.py
```

### Content assertions

- `grep -q "^def append_input(record_root: Path | str, initial: Initial\[Any\]) -> int:" src/substrate/topology/at_rest.py`
- `sh -c '! grep -rn "at_rest import" src/substrate/runtime'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/topology/at_rest.py tests/topology/test_at_rest.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/topology/at_rest.py tests/topology/test_at_rest.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/topology/at_rest.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/topology/test_at_rest.py tests/runtime/test_append_at_rest.py tests/test_structure.py` returns 0

## observation contract

The records the ten tests write are the observation. After a pause the five events added are the start, `ProducerStarted`, the event, `ProducerCompleted` and the pause, in that order.

## rules

- 12: it uses `prepare_outside_start`, `resolve`, `resolve_lifecycle`, `recover_and_read`, `hot_segment`, `resolve_blob_payload`, `RecordWriter`, `acquire_lock` and `release_lock`.
- 14: `append_input` names the steps; each helper does one.
- 18: what is refused is decided from the events read, before anything is written.
- 19: the lock and the writer are closed by a `with`.

## done criteria

An event that arrives while no run goes on is on the record with the Producer it came from, and the next run goes on from there.

## notes

The order of the added events is the order a live run writes them in. The body of the Producer is not run: an input Producer yields what it is started with, so its event is `start.input`.

`append_at_rest` keeps its own copy of the checks and of the pause until pass 6 removes the module. The form rules that it does not import this one, and the plan keeps the deprecated forms beside the new until then.

`append_at_rest` wrote the pause back as the payload it found. This one reads it as a `TerminationMatched` and writes it again; the first test shows the payload is the same.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files and one line of the form's tree, one concept.
