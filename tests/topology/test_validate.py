# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests what a Topology accepts and refuses before a run, and the bodies a run is given."""

from collections.abc import AsyncIterator
from dataclasses import dataclass, replace
from enum import StrEnum

import pytest
from msgspec import Struct, defstruct

from substrate.event.lifecycle import ProducerFailed
from substrate.exceptions import RegistrationError
from substrate.producer.producer import Body, Producer
from substrate.route import Route, Slot
from substrate.topology.topology import Initial, Topology
from substrate.trigger import Trigger, WallClock, WhileTrue
from substrate.view.view import View, ViewName


class Draft(Struct, frozen=True):
    words: int


class Loose(Struct):
    words: int


class Reserved(StrEnum):
    KIND = "substrate.writer"


@dataclass
class _DeafProjection:
    kinds: frozenset[str] = frozenset()
    producers: frozenset[str] = frozenset()

    def value(self) -> None:
        return None


async def writer(_input: None, /) -> AsyncIterator[Draft]:
    yield Draft(words=1)


_WRITER = Producer(writer, (Draft,))


def _topology(
    producer: Producer[None, Draft] = _WRITER, **declared: tuple[object, ...]
) -> Topology:
    return Topology(producers=(producer,), initial=(Initial(producer, None),), **declared)


def test_a_topology_a_run_can_drive_is_not_refused() -> None:
    _topology().validate()


@pytest.mark.parametrize(
    ("topology", "message"),
    [
        (_topology(replace(_WRITER, name=Reserved.KIND)), "reserved"),
        (_topology(replace(_WRITER, emits=(Loose,))), "not frozen"),
        (_topology(replace(_WRITER, emits=(int,))), "not a msgspec Struct"),
        (_topology(views=(View(ViewName("deaf"), _DeafProjection, str),)), 'view "deaf"'),
        (_topology(triggers=(Trigger((), _WRITER, lambda context: None),)), "trigger"),
        (_topology(routes=(Route((), Slot(int), int),)), "route"),
        (
            Topology(producers=(_WRITER,), initial=(Initial(Producer(writer, (), key=2), None),)),
            "unknown Producer kind",
        ),
    ],
)
def test_a_topology_no_run_can_drive_is_refused(topology: Topology, message: str) -> None:
    with pytest.raises(RegistrationError, match=message):
        topology.validate()


@pytest.mark.parametrize(
    "listeners",
    [
        {"triggers": (Trigger(ProducerFailed, _WRITER, lambda context: None),)},
        {"routes": (Route(ProducerFailed, Slot(str), lambda failed: failed.error),)},
    ],
)
def test_a_part_may_listen_to_an_event_the_run_emits(
    listeners: dict[str, tuple[object, ...]],
) -> None:
    _topology(**listeners).validate()


def test_an_event_that_only_shares_the_name_of_a_lifecycle_event_is_refused() -> None:
    namesake = defstruct("ProducerFailed", [("error", str)], frozen=True)

    with pytest.raises(ValueError, match="no producer emits ProducerFailed"):
        _topology(triggers=(Trigger(namesake, _WRITER, lambda context: None),))


def test_each_run_gets_its_own_body_of_a_producer_with_state() -> None:
    def make() -> Body[None, Draft]:
        async def body(_input: None, /) -> AsyncIterator[Draft]:
            yield Draft(words=1)

        return body

    topology = _topology(replace(_WRITER, state=make))

    first, second = topology.bodies_for_run(), topology.bodies_for_run()

    assert list(first) == ["writer"]
    assert first["writer"] is not second["writer"]


def test_a_state_factory_that_raises_is_refused_by_name() -> None:
    def broken() -> Body[None, Draft]:
        raise OSError("no socket at build time")

    with pytest.raises(RegistrationError, match='"writer".*no socket at build time'):
        _topology(replace(_WRITER, state=broken)).bodies_for_run()


@pytest.mark.parametrize(
    "declared", [{"cooldown": WallClock(1.0)}, {"policy": WhileTrue(WallClock(1.0))}]
)
def test_a_wall_clock_cooldown_is_found_on_the_trigger_and_on_its_policy(
    declared: dict[str, WallClock | WhileTrue],
) -> None:
    trigger = Trigger(Draft, _WRITER, lambda context: None, **declared)

    assert _topology(triggers=(trigger,)).has_wall_clock_cooldown
    assert not _topology().has_wall_clock_cooldown
