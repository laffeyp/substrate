# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Liveness / termination regression tests (Priority-A safety net).

A self-feeding Trigger — a Producer emitting an event its OWN Trigger subscribes to —
is the kernel's named divergence hazard ("the substrate provides the tools to prevent
it [firing policies, keyed dedup, TerminationPolicy] but does not detect it", kernel §6).
That bug class manifests as a HANG, not a failed assertion, so it must be caught by a
hard timeout. Every test here carries an explicit timeout and asserts the run TERMINATES
with a finite, expected event count when properly bounded.

The suite-wide `timeout = 30` (pyproject) is the backstop; the per-test marks below are
tighter so a regression fails in a couple of seconds, never wedges the machine."""

from enum import StrEnum

import pytest
from msgspec import Struct

from substrate.kernel.log.record_reader import read_record
from substrate.kernel.runtime import Runtime
from substrate.kernel.trigger import Once, PerEvent, PerKey
from substrate.kernel.termination import quiescence
from substrate.kernel.topology import Initial, Topology
from substrate.kernel.producer import Producer
from substrate.kernel.trigger import Trigger
from substrate.kernel.trigger import Logical


class Tick(Struct, frozen=True):
    n: int


class TriggerName(StrEnum):
    FEEDBACK = "feedback"


async def one_tick(_input):
    yield Tick(n=1)


_once_seed = Producer(one_tick, (Tick,), key="seed")
_once_echo = Producer(one_tick, (Tick,), key="echo")
_self_feed_once_topo = Topology(
    producers=(_once_seed, _once_echo),
    initial=(Initial(_once_seed, input=None),),
    triggers=(
        Trigger(
            on=Tick,
            start=_once_echo,
            input=lambda ctx: None,
            policy=Once(),
            name=TriggerName.FEEDBACK,
        ),
    ),
    termination=quiescence(),
)


@pytest.mark.timeout(10)
async def test_self_feeding_trigger_bounded_by_once_terminates(tmp_path):
    result = await Runtime(tmp_path / "run").run(_self_feed_once_topo)
    assert result.status == "finalised"
    fired = [
        e
        for e in read_record(tmp_path / "run")
        if e["kind"] == "substrate.TriggerFired" and e["payload"]["trigger_id"] == "feedback"
    ]
    assert len(fired) == 1


async def emit_n(inp):
    for n in range(inp["count"]):
        yield Tick(n=n)


_cooldown_seed = Producer(emit_n, (Tick,), key="seed")
_cooldown_echo = Producer(one_tick, (Tick,), key="echo")
_self_feed_cooldown_topo = Topology(
    producers=(_cooldown_seed, _cooldown_echo),
    initial=(Initial(_cooldown_seed, input={"count": 3}),),
    triggers=(
        Trigger(
            on=Tick,
            start=_cooldown_echo,
            input=lambda ctx: None,
            policy=PerEvent(),
            cooldown=Logical(10_000),
            name=TriggerName.FEEDBACK,
        ),
    ),
    termination=quiescence(),
)


@pytest.mark.timeout(10)
async def test_self_feeding_trigger_bounded_by_cooldown_terminates(tmp_path):
    result = await Runtime(tmp_path / "run").run(_self_feed_cooldown_topo)
    assert result.status == "finalised"
    fired = [
        e
        for e in read_record(tmp_path / "run")
        if e["kind"] == "substrate.TriggerFired" and e["payload"]["trigger_id"] == "feedback"
    ]
    assert len(fired) == 1


_perkey_seed = Producer(emit_n, (Tick,), key="seed")
_perkey_echo = Producer(one_tick, (Tick,), key="echo")
_self_feed_perkey_topo = Topology(
    producers=(_perkey_seed, _perkey_echo),
    initial=(Initial(_perkey_seed, input={"count": 3}),),
    triggers=(
        Trigger(
            on=Tick,
            start=_perkey_echo,
            input=lambda ctx: None,
            policy=PerKey(lambda event: event.payload["n"]),
            name=TriggerName.FEEDBACK,
        ),
    ),
    termination=quiescence(),
)


@pytest.mark.timeout(10)
async def test_self_feeding_trigger_bounded_by_perkey_terminates(tmp_path):
    result = await Runtime(tmp_path / "run").run(_self_feed_perkey_topo)
    assert result.status == "finalised"
    fired = [
        e
        for e in read_record(tmp_path / "run")
        if e["kind"] == "substrate.TriggerFired" and e["payload"]["trigger_id"] == "feedback"
    ]
    assert len(fired) == 3
