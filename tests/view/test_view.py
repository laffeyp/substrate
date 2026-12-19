# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the View: what it listens to, its fold, its value, and a fresh one for each run."""

import pytest
from msgspec import Struct

from substrate.event import Event, Subscription
from substrate.event.lifecycle import ProducerStarted
from substrate.producer.producer import Producer
from substrate.view.view import View, ViewName


class Reading(Struct, frozen=True):
    celsius: int


async def sensor(_input):
    yield Reading(celsius=20)


def _reading(celsius):
    return Event(
        seq=0,
        kind="Reading",
        schema="Reading@1",
        producer=None,
        t=0.0,
        payload={"celsius": celsius},
    )


def _warmest(on=Reading):
    return View(
        ViewName("warmest"),
        lambda: None,
        lambda celsius: celsius,
        on=on,
        fold=lambda warmest, event: max(event.payload["celsius"], warmest or 0),
    )


class _ReadingCount:
    deterministic = True

    def __init__(self):
        self.subscription = Subscription(kinds=frozenset({"Reading"}))
        self._count = 0

    def update(self, event):
        self._count += 1

    def value(self):
        return self._count


def test_a_view_folds_each_event_into_its_value():
    view = _warmest()

    for celsius in (18, 24, 21):
        view.update(_reading(celsius))

    assert view.value() == 24


def test_a_view_for_a_new_run_has_folded_nothing():
    view = _warmest()
    view.update(_reading(24))

    fresh = view.for_new_run()

    assert fresh.value() is None
    assert view.value() == 24


def test_a_run_s_view_leaves_the_declared_view_empty():
    declared = _warmest()

    declared.for_new_run().update(_reading(24))

    assert declared.value() is None


def test_a_view_listens_to_event_types_and_producers():
    view = _warmest(on=(Reading, ProducerStarted, Producer(sensor, (Reading,))))

    assert view.kinds == {"Reading", "substrate.ProducerStarted"}
    assert view.producers == {"sensor"}
    assert view.subscription == Subscription(kinds=view.kinds, producers=view.producers)


def test_a_view_that_folds_must_say_what_it_listens_to():
    with pytest.raises(ValueError, match="given together"):
        _warmest(on=())


def test_a_view_that_listens_must_say_how_it_folds():
    with pytest.raises(ValueError, match="given together"):
        View(ViewName("readings"), list, tuple, on=Reading)


def test_the_old_form_folds_through_the_projection_it_makes():
    view = View(ViewName("readings"), _ReadingCount, str)

    view.update(_reading(18))
    view.update(_reading(24))

    assert view.subscription == Subscription(kinds=frozenset({"Reading"}))
    assert view.value() == "2"
    assert view.for_new_run().value() == "0"
