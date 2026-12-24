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


async def test_an_input_of_a_reserved_kind_leaves_the_record_as_it_was(tmp_path):
    before = await _recorded(_PAUSING, tmp_path)

    class Forged(Struct, frozen=True):
        text: str

    Forged.__name__ = "substrate.Forged"

    with pytest.raises(RegistrationError, match="reserved"):
        append_input(tmp_path, Initial(_INPUTS, Forged(text="x")))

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
