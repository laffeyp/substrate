# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests what a Trigger's context reads by View and by Slot, with and without a namespace."""

from dataclasses import replace

import pytest
from msgspec import Struct

from substrate.event import Event
from substrate.route import Slot
from substrate.trigger import Ctx
from substrate.view.standard import kind_count


class Draft(Struct, frozen=True):
    words: int


_DRAFT = Event(seq=4, kind="Draft", schema="Draft@1", producer=None, t=0.0, payload={"words": 9})
_DRAFTS = kind_count(Draft)
_LATEST = Slot(int, name="latest")


def _context(views, staged, namespace=None):
    return Ctx(_DRAFT, Draft, {view.wire_name: view for view in views}, staged, namespace)


def _counted(view, times):
    counted = view.for_new_run()
    for _ in range(times):
        counted.update(_DRAFT)
    return counted


def test_a_context_reads_the_event_the_views_and_the_slots():
    context = _context([_counted(_DRAFTS, 2)], {"latest": 9})

    assert context.event == Draft(words=9)
    assert (context[_DRAFTS], context[_LATEST]) == (2, 9)


def test_a_slot_with_nothing_staged_reads_as_none():
    assert _context([], {})[_LATEST] is None


@pytest.mark.parametrize(("namespace", "expected"), [("left", (3, 7)), ("right", (1, 9))])
def test_a_namespaced_context_reads_its_own_parts_and_else_the_shared_ones(namespace, expected):
    shared = _counted(_DRAFTS, 1)
    own = _counted(replace(_DRAFTS, namespace="left"), 3)
    context = _context([shared, own], {"latest": 9, "left-latest": 7}, namespace)

    assert (context[_DRAFTS], context[_LATEST]) == expected


def test_a_declared_slot_of_its_own_with_nothing_staged_hides_the_shared_one():
    context = _context([], {"latest": 9, "left-latest": None}, "left")

    assert context[_LATEST] is None
