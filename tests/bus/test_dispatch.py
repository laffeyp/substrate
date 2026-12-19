# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests which parts an event reaches: by kind, by Producer, each once and in declared order."""

from dataclasses import dataclass

import pytest

from substrate.bus.dispatch import Dispatch
from substrate.event import Event, ProducerRef


@dataclass(frozen=True)
class _Part:
    name: str
    kinds: frozenset[str] = frozenset()
    producers: frozenset[str] = frozenset()


_PARTS = (
    _Part("letters", kinds=frozenset({"Alpha", "Beta", "Gamma"})),
    _Part("alpha", kinds=frozenset({"Alpha"})),
    _Part("alpha-again", kinds=frozenset({"Alpha"})),
    _Part("worker", producers=frozenset({"worker"})),
    _Part("instance", producers=frozenset({"01INSTANCE"})),
    _Part("alpha-worker", kinds=frozenset({"Alpha"}), producers=frozenset({"worker"})),
    _Part("beta-worker", kinds=frozenset({"Beta"}), producers=frozenset({"worker"})),
)
_ALL_NAMES = [part.name for part in _PARTS]
_WORKER = ProducerRef(kind="worker", instance="01OTHER")
_NAMED_WORKER = ProducerRef(kind="worker", instance="01INSTANCE")
_IDLE = ProducerRef(kind="idle", instance="01OTHER")
_NAMED_IDLE = ProducerRef(kind="idle", instance="01INSTANCE")


def _event(kind, producer=None):
    return Event(seq=1, kind=kind, schema=f"{kind}@1", producer=producer, t=0.0, payload={})


@pytest.mark.parametrize(
    ("event", "names"),
    [
        (_event("Alpha"), ["letters", "alpha", "alpha-again", "alpha-worker"]),
        (_event("Beta"), ["letters", "beta-worker"]),
        (_event("Gamma"), ["letters"]),
        (_event("Other"), []),
        (_event("Alpha", _NAMED_WORKER), _ALL_NAMES),
        (_event("Alpha", _WORKER), [name for name in _ALL_NAMES if name != "instance"]),
        (_event("Beta", _WORKER), ["letters", "worker", "alpha-worker", "beta-worker"]),
        (_event("Gamma", _NAMED_IDLE), ["letters", "instance"]),
        (_event("Other", _IDLE), []),
        (_event("Other", _NAMED_WORKER), ["worker", "instance", "alpha-worker", "beta-worker"]),
    ],
)
def test_an_event_reaches_each_part_that_listens_once_in_declared_order(event, names):
    dispatch = Dispatch(_PARTS, producers_of=lambda part: part.producers)

    assert [part.name for part in dispatch.parts_reached_by(event)] == names


def test_parts_that_listen_to_kinds_alone_are_not_reached_by_producer():
    dispatch = Dispatch(_PARTS)

    assert dispatch.parts_reached_by(_event("Other", _WORKER)) == []


def test_no_parts_are_reached_when_there_are_none():
    assert Dispatch([]).parts_reached_by(_event("Alpha")) == []
