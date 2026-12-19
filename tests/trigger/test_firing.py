# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests what one Trigger answers to an event: a start, a recorded failure, or nothing."""

import pytest
from msgspec import Struct

from substrate.event import Event, ProducerRef
from substrate.event.lifecycle import InputBuildFailed, PredicateQuarantined
from substrate.producer.producer import Producer
from substrate.producer.start import ProducerStart
from substrate.record.record_writer import RecordWriter
from substrate.trigger import Logical, Once, PerKey, Trigger
from substrate.trigger.firing import Firing


class Draft(Struct, frozen=True):
    words: int


async def judge(_draft):
    yield None


_WRITER = ProducerRef(kind="writer", instance="01WRITER")


def _draft(words):
    return Event(
        seq=words,
        kind="Draft",
        schema="Draft@1",
        producer=_WRITER,
        t=0.0,
        payload={"words": words},
    )


@pytest.fixture
def record(tmp_path):
    writer = RecordWriter(tmp_path)
    yield writer
    writer.close()


def _firing(record, *, build=lambda context: context.event, budget_us=10**9, **declared):
    trigger = Trigger(on=Draft, start=Producer(judge, ()), input=build, **declared)
    return Firing(trigger, record, budget_us=budget_us, hysteresis_k=2)


def _answers(firing, *words):
    return [firing.answer(_draft(count), {}, {}) for count in words]


def _started(answers):
    return [isinstance(answer, ProducerStart) for answer in answers]


def test_a_trigger_that_holds_starts_its_producer_under_the_event_s_producer(record):
    (start,) = _answers(_firing(record), 7)

    assert start.producer.kind == "judge"
    assert start.producer.parent == _WRITER.instance
    assert start.input == Draft(words=7)
    assert start.fired.trigger_id == "judge-on-draft"


def test_a_predicate_that_says_no_starts_nothing(record):
    firing = _firing(record, when=lambda context: context.event.words > 5)

    assert _started(_answers(firing, 3, 8)) == [False, True]


@pytest.mark.parametrize(
    ("declared", "started"),
    [
        ({}, [True, True, True]),
        ({"policy": Once()}, [True, False, False]),
        ({"policy": PerKey(lambda event: event.payload["words"])}, [True, False, True]),
        ({"cooldown": Logical(2)}, [True, False, True]),
    ],
)
def test_the_policy_and_the_cooldown_decide_how_often_it_fires(record, declared, started):
    assert _started(_answers(_firing(record, **declared), 1, 1, 2)) == started


def test_a_predicate_that_raises_is_quarantined_for_the_run(record):
    firing = _firing(record, when=lambda context: context.event.missing)

    first, second = _answers(firing, 1, 2)

    assert isinstance(first, PredicateQuarantined)
    assert first.reason == "exception"
    assert second is None
    assert firing.is_quarantined


def test_a_predicate_over_its_budget_k_times_in_a_row_is_quarantined(record):
    first, second = _answers(_firing(record, budget_us=-1), 1, 2)

    assert isinstance(first, ProducerStart)
    assert isinstance(second, PredicateQuarantined)
    assert second.reason == "budget"


def test_an_input_that_raises_is_recorded_with_its_firing_key(record):
    def build(_context):
        raise LookupError("no such draft")

    policy = PerKey(lambda event: event.payload["words"])
    (failed,) = _answers(_firing(record, build=build, policy=policy), 4)

    assert failed == InputBuildFailed(
        trigger_id="judge-on-draft", firing_key=4, error="LookupError: no such draft"
    )
