# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the Predicate: its answer, its name, its combinations, and `completed`."""

import msgspec
import pytest

from substrate.event import Event, ProducerRef
from substrate.event.lifecycle import ProducerCompleted, ProducerFailed
from substrate.predicate.predicate import Predicate, always, completed
from substrate.producer.producer import Producer
from substrate.termination.policy import TermContext


def is_even(number):
    return number % 2 == 0


def is_large(number):
    return number > 10


async def judge(_input):
    yield None


_JUDGE = ProducerRef(kind="judge", instance="01J")
_SCOUT = ProducerRef(kind="scout", instance="01S")


def _context_after(lifecycle_event):
    event = Event(
        seq=0,
        kind=lifecycle_event.wire_kind,
        schema=f"{lifecycle_event.wire_kind}@1",
        producer=None,
        t=0.0,
        payload=msgspec.to_builtins(lifecycle_event),
    )
    return TermContext(
        event=event, quiescent=False, running=0, started=1, completed=1, counts=lambda kind: 0
    )


@pytest.mark.parametrize(("number", "answer"), [(12, True), (4, False), (11, False), (3, False)])
def test_and_holds_only_when_both_rules_hold(number, answer):
    even_and_large = Predicate(is_even) & Predicate(is_large)

    assert even_and_large(number) is answer


@pytest.mark.parametrize(("number", "answer"), [(12, True), (4, True), (11, True), (3, False)])
def test_or_holds_unless_both_rules_fail(number, answer):
    even_or_large = Predicate(is_even) | Predicate(is_large)

    assert even_or_large(number) is answer


@pytest.mark.parametrize(("number", "answer"), [(4, False), (3, True)])
def test_not_holds_when_the_rule_fails(number, answer):
    odd = ~Predicate(is_even)

    assert odd(number) is answer


def test_and_does_not_ask_the_second_rule_when_the_first_says_no():
    asked = []

    answer = (Predicate(is_even) & asked.append)(3)

    assert answer is False
    assert asked == []


def test_a_predicate_is_named_after_its_rule():
    assert Predicate(is_even).name == "is_even"


def test_an_unnamed_rule_and_a_combination_have_no_name():
    assert Predicate(lambda number: True).name is None
    assert (Predicate(is_even) & is_large).name is None


def test_always_holds_for_any_context():
    assert always(None) is True


def test_completed_holds_when_that_producer_completes():
    judge_completed = completed(Producer(judge, ()))

    assert judge_completed(_context_after(ProducerCompleted(producer=_JUDGE)))


@pytest.mark.parametrize(
    "lifecycle_event",
    [ProducerCompleted(producer=_SCOUT), ProducerFailed(producer=_JUDGE, error="boom")],
)
def test_completed_does_not_hold_for_another_producer_or_a_failure(lifecycle_event):
    judge_completed = completed(Producer(judge, ()))

    assert not judge_completed(_context_after(lifecycle_event))
