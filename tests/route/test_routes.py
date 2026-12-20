# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the kinds a Route listens to, its value read in the same cycle, and a bad input."""

from enum import StrEnum

from msgspec import Struct

from substrate.event.kinds import INJECTION_APPLIED, INPUT_BUILD_FAILED, PRODUCER_STARTED
from substrate.event.lifecycle import ProducerFailed
from substrate.producer.producer import Producer
from substrate.record.record_reader import read_record
from substrate.route import Route, Slot
from substrate.topology.topology import Initial, Topology
from substrate.trigger import Trigger
from substrate_testing.assertions import assert_event


class CountReached(Struct, frozen=True):
    n: int


class Echoed(Struct, frozen=True):
    echoed: int


class _TriggerName(StrEnum):
    BAD_BUILD = "bad-build"


async def counter(_input):
    for n in (1, 2, 3):
        yield CountReached(n=n)


async def echo(given):
    yield Echoed(echoed=given["last_n"])


_COUNTER = Producer(counter, (CountReached,))
_ECHO = Producer(echo, (Echoed,))
_LAST_N = Slot(int, name="last_n")


def _counting(trigger, *routes):
    return Topology(
        producers=(_COUNTER, _ECHO),
        initial=(Initial(_COUNTER, None),),
        routes=routes,
        triggers=(trigger,),
    )


async def test_a_trigger_reads_what_a_route_staged_for_the_same_event(tmp_path):
    topology = _counting(
        Trigger(on=CountReached, start=_ECHO, input=lambda context: {"last_n": context[_LAST_N]}),
        Route(on=CountReached, into=_LAST_N, transform=lambda event: event.n, name="stash-n"),
    )

    await topology.run(tmp_path)

    echoed = [
        frame["payload"]["echoed"] for frame in read_record(tmp_path) if frame["kind"] == "Echoed"
    ]
    assert sorted(echoed) == [1, 2, 3]
    assert_event(tmp_path, INJECTION_APPLIED, target_input_slot="last_n")


async def test_an_input_that_cannot_be_recorded_starts_nothing_and_is_recorded(tmp_path):
    topology = _counting(
        Trigger(
            on=CountReached,
            start=_ECHO,
            input=lambda context: object(),
            name=_TriggerName.BAD_BUILD,
        )
    )

    await topology.run(tmp_path)

    assert_event(tmp_path, INPUT_BUILD_FAILED, trigger_id="bad-build")
    started = [
        frame["payload"]["producer"]["kind"]
        for frame in read_record(tmp_path)
        if frame["kind"] == PRODUCER_STARTED
    ]
    assert started == ["counter"]


def test_a_route_listens_to_the_recorded_kinds_of_its_event_types():
    route = Route(on=(CountReached, ProducerFailed), into=_LAST_N, transform=lambda event: 0)

    assert route.kinds == {"CountReached", "substrate.ProducerFailed"}
