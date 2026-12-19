# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the kind an event type is recorded under."""

from msgspec import Struct

from substrate.event.kinds import PRODUCER_COMPLETED, recorded_kind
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
