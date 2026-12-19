# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the kinds event types are recorded under, and what an `on` names."""

from msgspec import Struct

from substrate.event.kinds import (
    PRODUCER_COMPLETED,
    recorded_kind,
    recorded_kinds,
    sources_in,
)
from substrate.event.lifecycle import ProducerCompleted


class CountReached(Struct, frozen=True):
    n: int


class CableLaid(Struct, frozen=True):
    wire_kind: str


def test_a_lifecycle_event_is_recorded_under_its_reserved_kind():
    assert recorded_kind(ProducerCompleted) == PRODUCER_COMPLETED


def test_an_application_event_is_recorded_under_its_class_name():
    assert recorded_kind(CountReached) == "CountReached"


def test_a_field_named_wire_kind_does_not_name_the_kind():
    assert recorded_kind(CableLaid) == "CableLaid"


def test_several_event_types_give_the_kind_of_each():
    assert recorded_kinds((CountReached, ProducerCompleted)) == {"CountReached", PRODUCER_COMPLETED}


def test_an_on_that_names_one_source_gives_a_tuple_of_it():
    assert sources_in(CountReached) == (CountReached,)


def test_an_on_that_names_several_sources_gives_them_in_order():
    assert sources_in((CountReached, CableLaid)) == (CountReached, CableLaid)
