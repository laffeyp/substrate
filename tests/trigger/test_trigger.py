# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the id a Trigger takes from its Predicate and the kinds it listens to."""

import pytest
from msgspec import Struct

from substrate.event.lifecycle import ProducerFailed
from substrate.predicate.predicate import Predicate
from substrate.producer.producer import Producer
from substrate.trigger import Trigger


class Draft(Struct, frozen=True):
    words: int


class Verdict(Struct, frozen=True):
    accepted: bool


async def judge(_draft):
    yield Verdict(accepted=True)


def is_long(context):
    return context.event.words > 100


def is_short(context):
    return context.event.words < 10


def _judging(on=Draft, **when):
    return Trigger(on=on, start=Producer(judge, (Verdict,)), input=lambda c: c.event, **when)


@pytest.mark.parametrize("when", [Predicate(is_long), is_long])
def test_a_trigger_id_holds_the_name_of_its_predicate(when):
    assert _judging(when=when).id == "judge-is-long-on-draft"


@pytest.mark.parametrize(
    "when", [Predicate(is_long) | Predicate(is_short), Predicate(lambda c: True), lambda c: True]
)
def test_a_predicate_without_a_name_adds_nothing_to_the_id(when):
    assert _judging(when=when).id == "judge-on-draft"


def test_a_trigger_without_a_predicate_is_named_for_its_producer_and_event():
    assert _judging().id == "judge-on-draft"


def test_a_trigger_listens_to_the_recorded_kinds_of_its_event_types():
    trigger = _judging(on=(Draft, ProducerFailed))

    assert trigger.kinds == {"Draft", "substrate.ProducerFailed"}
