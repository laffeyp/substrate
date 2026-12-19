# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the Bus during one run: the order it writes in, its phase, and what it counts."""

from collections import Counter

import pytest
from msgspec import Struct

from substrate.bus.exceptions import ReentrantAppendError
from substrate.bus.open_bus import OpenBus
from substrate.bus.phase import RunPhase
from substrate.bus.resolution import Emission
from substrate.event import Event, ProducerRef
from substrate.event.kinds import (
    INJECTION_APPLIED,
    INPUT_BUILD_FAILED,
    PRODUCER_COMPLETED,
    PRODUCER_FAILED,
    PRODUCER_STARTED,
    RUN_FINALISED,
    TRIGGER_FIRED,
)
from substrate.event.lifecycle import ProducerCompleted, ProducerStarted
from substrate.producer.producer import Producer
from substrate.record.record_reader import read_record
from substrate.record.record_writer import RecordWriter
from substrate.route import Route, Slot
from substrate.trigger import Trigger
from substrate.trigger.firing import Firing
from substrate.view.standard import kind_count
from substrate.view.view import View, ViewName


class Draft(Struct, frozen=True):
    words: int


async def writer(_input):
    yield Draft(words=1)


async def judge(_words):
    yield None


_WRITER = Producer(writer, (Draft,))
_JUDGE = Producer(judge, ())
_LATEST = Slot(int, name="latest")
_INSTANCE = ProducerRef(kind="writer", instance="01W")


@pytest.fixture
def record(tmp_path):
    record_writer = RecordWriter(tmp_path)
    yield record_writer
    record_writer.close()


def _open(record, *, views=(), routes=(), triggers=()):
    return OpenBus(
        record,
        producers=(_WRITER, _JUDGE),
        views=views,
        routes=routes,
        firings=[Firing(t, record, budget_us=10**9, hysteresis_k=3) for t in triggers],
        admission=8,
    )


def _kinds(tmp_path):
    return [frame["kind"] for frame in read_record(tmp_path)]


def _doubling(transform):
    return Route(on=Draft, into=_LATEST, transform=transform)


def test_a_trigger_reads_the_view_and_the_route_of_the_same_event(record, tmp_path):
    drafts = kind_count(Draft)
    trigger = Trigger(
        on=Draft, start=_JUDGE, input=lambda context: [context[drafts], context[_LATEST]]
    )
    bus = _open(
        record,
        views=(drafts,),
        routes=(_doubling(lambda draft: draft.words * 2),),
        triggers=(trigger,),
    )

    bus.process(Emission(_INSTANCE, Draft(words=3)))

    assert [start.input for start in bus.take_starts()] == [[1, 6]]
    assert _kinds(tmp_path) == ["Draft", INJECTION_APPLIED, TRIGGER_FIRED]
    assert [frame["seq"] for frame in read_record(tmp_path)] == [0, 1, 2]


def test_a_view_that_raises_ends_the_run(record, tmp_path):
    def explode(_state, _event):
        raise RuntimeError("no room")

    broken = View(ViewName("broken"), list, tuple, on=Draft, fold=explode)
    bus = _open(record, views=(broken,), triggers=(Trigger(Draft, _JUDGE, lambda c: None),))

    bus.process(Emission(_INSTANCE, Draft(words=3)))
    bus.process(Emission(_INSTANCE, Draft(words=4)))

    assert bus.phase is RunPhase.FAILED
    assert bus.take_starts() == []
    assert _kinds(tmp_path) == ["Draft", RUN_FINALISED]


def test_a_route_that_raises_is_recorded_and_the_run_goes_on(record, tmp_path):
    bus = _open(record, routes=(_doubling(lambda draft: draft.missing),))

    bus.process(Emission(_INSTANCE, Draft(words=3)))

    assert bus.phase is RunPhase.RUNNING
    assert _kinds(tmp_path) == ["Draft", INPUT_BUILD_FAILED]


def test_the_bus_counts_the_producers_that_run(record):
    bus = _open(record, triggers=(Trigger(Draft, _JUDGE, lambda context: None),))
    bus.process(Emission(_INSTANCE, Draft(words=3)))

    (start,) = bus.take_starts()
    bus.process(ProducerStarted(producer=start.producer))
    running = bus.running
    bus.process(ProducerCompleted(producer=start.producer))

    assert running == 1
    assert (bus.running, bus.started, bus.ended) == (0, 1, 1)
    assert bus.count(PRODUCER_STARTED) == bus.count(PRODUCER_COMPLETED) == 1
    assert bus.is_quiescent


async def test_a_batch_holds_everything_that_waits_in_order(record):
    bus = _open(record)
    await bus.submit(_INSTANCE, Draft(words=1))
    bus.put(ProducerCompleted(producer=_INSTANCE))

    batch = await bus.next_batch()

    assert batch == [
        Emission(_INSTANCE, Draft(words=1)),
        ProducerCompleted(producer=_INSTANCE),
    ]


def test_a_submit_from_inside_the_cycle_is_refused(record):
    refused = []

    def submit_again(context):
        with pytest.raises(ReentrantAppendError) as caught:
            bus.submit(_INSTANCE, context.event).send(None)
        refused.append(caught)
        return False

    bus = _open(record, triggers=(Trigger(Draft, _JUDGE, lambda c: None, when=submit_again),))

    bus.process(Emission(_INSTANCE, Draft(words=3)))

    assert len(refused) == 1


def test_a_restored_bus_goes_on_where_the_record_ends(record, tmp_path):
    drafts = kind_count(Draft)
    trigger = Trigger(on=Draft, start=_JUDGE, input=lambda context: context[drafts])
    earlier = Event(
        seq=6, kind="Draft", schema="Draft@1", producer=_INSTANCE, t=0.0, payload={"words": 1}
    )
    bus = _open(record, views=(drafts,), triggers=(trigger,))

    bus.restore([earlier], Counter({"Draft": 1}))
    bus.process(Emission(_INSTANCE, Draft(words=2)))

    assert [start.input for start in bus.take_starts()] == [2]
    assert bus.count("Draft") == 2
    assert bus.last_event is not None
    assert bus.last_event.seq == 8


def test_a_restored_bus_goes_on_counting_the_producers_that_ended(record):
    bus = _open(record)

    bus.restore([], Counter({PRODUCER_STARTED: 3, PRODUCER_COMPLETED: 1, PRODUCER_FAILED: 1}))
    bus.process(ProducerCompleted(producer=_INSTANCE))

    assert (bus.started, bus.ended) == (3, 3)


def test_the_bus_has_starts_until_they_are_taken(record):
    bus = _open(record, triggers=(Trigger(Draft, _JUDGE, lambda context: None),))
    had_starts_at_first = bus.has_starts

    bus.process(Emission(_INSTANCE, Draft(words=3)))
    had_starts_once_fired = bus.has_starts
    bus.take_starts()

    assert (had_starts_at_first, had_starts_once_fired, bus.has_starts) == (False, True, False)
