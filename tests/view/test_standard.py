# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the value of each standard View after the events it listens to."""

from enum import StrEnum

import msgspec
import pytest
from msgspec import Struct

from substrate.event import Event, ProducerRef
from substrate.event.kinds import recorded_kind
from substrate.event.lifecycle import ProducerCompleted, ProducerFailed, ProducerStarted
from substrate.producer.producer import Producer
from substrate.view.standard import (
    kind_buffer,
    kind_count,
    kind_latest,
    producer_buffer,
    started_completed_counts,
)


class Draft(Struct, frozen=True):
    text: str


class Note(Struct, frozen=True):
    text: str


class _Name(StrEnum):
    DRAFTS = "drafts"


async def writer(_input):
    yield Draft(text="a")
    yield Note(text="b")


_WRITER = Producer(writer, (Draft, Note))


def _event(content):
    kind = recorded_kind(type(content))
    return Event(
        seq=0,
        kind=kind,
        schema=f"{kind}@1",
        producer=None,
        t=0.0,
        payload=msgspec.to_builtins(content),
    )


def _value_after(view, *contents):
    folded = view.for_new_run()
    for content in contents:
        folded.update(_event(content))
    return folded.value()


def test_a_kind_buffer_holds_every_event_of_the_type_in_order():
    assert _value_after(kind_buffer(Draft), Draft("a"), Draft("b")) == (Draft("a"), Draft("b"))


def test_a_kind_count_counts_the_events():
    assert _value_after(kind_count(Draft), Draft("a"), Draft("b")) == 2


def test_a_kind_latest_holds_the_last_event():
    assert _value_after(kind_latest(Draft), Draft("a"), Draft("b")) == Draft("b")


def test_a_kind_latest_is_none_before_the_first_event():
    assert kind_latest(Draft).value() is None


def test_a_producer_buffer_gives_each_event_its_own_type():
    contents = (Draft("a"), Note("b"), Draft("c"))

    assert _value_after(producer_buffer(_WRITER), *contents) == contents


def test_a_producer_buffer_listens_to_the_producer():
    assert producer_buffer(_WRITER).producers == {"writer"}


def test_started_and_ended_instances_are_counted_by_producer_kind():
    scout = ProducerRef(kind="scout", instance="01S")
    judge = ProducerRef(kind="judge", instance="01J")

    counts = _value_after(
        started_completed_counts(),
        ProducerStarted(producer=scout),
        ProducerStarted(producer=scout),
        ProducerStarted(producer=judge),
        ProducerCompleted(producer=scout),
        ProducerFailed(producer=judge, error="boom"),
    )

    assert counts.started == {"scout": 2, "judge": 1}
    assert counts.ended == {"scout": 1, "judge": 1}


def test_counts_already_read_do_not_change_with_later_events():
    view = started_completed_counts()
    start = _event(ProducerStarted(producer=ProducerRef(kind="scout", instance="01S")))
    view.update(start)
    read = view.value()

    view.update(start)

    assert read.started == {"scout": 1}
    assert view.value().started == {"scout": 2}


@pytest.mark.parametrize(
    ("view", "name"),
    [
        (kind_buffer(Draft), "kind-buffer-draft"),
        (kind_count(Draft), "kind-count-draft"),
        (kind_latest(Draft), "kind-latest-draft"),
        (producer_buffer(_WRITER), "producer-buffer-writer"),
        (started_completed_counts(), "started-completed-counts"),
        (kind_count(Draft, _Name.DRAFTS), "drafts"),
    ],
)
def test_a_standard_view_is_named_for_what_it_folds_unless_a_name_is_given(view, name):
    assert view.wire_name == name
