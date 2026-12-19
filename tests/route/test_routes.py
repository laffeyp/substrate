# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the kinds a Route listens to, its value read in the same cycle, and a bad input."""

from enum import StrEnum

from msgspec import Struct

from substrate.event.lifecycle import ProducerFailed
from substrate.record.record_reader import read_record
from substrate.runtime.execution import Runtime
from substrate.trigger import PerEvent
from substrate.termination.policy import quiescence
from substrate.testing_support.assertions import assert_event
from substrate.trigger import Ctx, Trigger
from substrate.topology.definition import Initial, Topology
from substrate.producer.producer import Producer
from substrate.route import Route, Slot


class CountReached(Struct, frozen=True):
    n: int


class Echoed(Struct, frozen=True):
    echoed: int


async def counter(_input):
    for n in (1, 2, 3):
        yield CountReached(n=n)


async def echo(inp):
    yield Echoed(echoed=inp["last_n"])


_counter = Producer(counter, (CountReached,))
_echo = Producer(echo, (Echoed,))
_last_n = Slot(int, name="last_n")


class _TriggerName(StrEnum):
    BAD_BUILD = "bad-build"


_route_topo = Topology(
    producers=(_counter, _echo),
    initial=(Initial(_counter, input=None),),
    routes=(
        Route(
            on=CountReached,
            into=_last_n,
            transform=lambda event: event.n,
            name="stash-n",
        ),
    ),
    triggers=(
        Trigger(
            on=CountReached,
            start=_echo,
            input=lambda ctx: {"last_n": ctx[_last_n]},
            policy=PerEvent(),
        ),
    ),
    termination=quiescence(),
)


async def test_route_staged_message_visible_same_cycle(tmp_path):
    await Runtime(tmp_path / "r").run(_route_topo)
    envs = list(read_record(tmp_path / "r"))
    echoed = sorted(e["payload"]["echoed"] for e in envs if e["kind"] == "Echoed")
    assert echoed == [1, 2, 3]
    assert_event(tmp_path / "r", "substrate.InjectionApplied", target_input_slot="last_n")


def _unsealable_input(_ctx: Ctx[CountReached]) -> object:
    return object()


_unsealable_topo = Topology(
    producers=(_counter, _echo),
    initial=(Initial(_counter, input=None),),
    triggers=(
        Trigger(
            on=CountReached,
            start=_echo,
            input=_unsealable_input,
            policy=PerEvent(),
            name=_TriggerName.BAD_BUILD,
        ),
    ),
    termination=quiescence(),
)


async def test_unsealable_input_becomes_input_build_failed(tmp_path):
    await Runtime(tmp_path / "r").run(_unsealable_topo)
    assert_event(tmp_path / "r", "substrate.InputBuildFailed", trigger_id="bad-build")
    started = [
        e
        for e in read_record(tmp_path / "r")
        if e["kind"] == "substrate.ProducerStarted" and e["payload"]["producer"]["kind"] == "echo"
    ]
    assert started == []


def test_a_route_listens_to_the_recorded_kinds_of_its_event_types():
    route = Route(on=(CountReached, ProducerFailed), into=_last_n, transform=lambda event: 0)

    assert route.kinds == {"CountReached", "substrate.ProducerFailed"}
