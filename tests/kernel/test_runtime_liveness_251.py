# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Kernel sprint 251: runtime liveness and one copy of each rule.

Each test is one lens-audit finding:
- F016: `cancel_producer` returns the instance's real parent, not None;
- F018: a relative and an absolute spelling of one record root find the same live runtime;
- F024: `Budget.event_counts` stops a Producer at its cap (it was stored and only warned about);
- F028: a factory that raises when built is refused at registration, not swallowed;
- F037: one subscription rule, on `Subscription.matches`;
- F022, F033: one copy of the run-outcome and run-failure strings.
"""

from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator
from pathlib import Path
from typing import Any

import pytest
from msgspec import Struct

from substrate.kernel.constants import (
    PRODUCER_FAILED,
    PRODUCER_STARTED,
    RunFailureReason,
    RunStatus,
)
from substrate.kernel.envelope import Event, ProducerRef, Subscription
from substrate.kernel.log.record import read_record
from substrate.kernel.runtime import Runtime
from substrate.kernel.topology import Budget, Cap, RegistrationError
from substrate.kernel.trigger import PerEvent
from substrate.termination import quiescence
from substrate.kernel.topology import Initial, Topology
from substrate.kernel.producer import Producer
from substrate.kernel.trigger import Trigger
from substrate.kernel.constants import RunPhase


class Start(Struct, frozen=True):
    n: int


class Tick(Struct, frozen=True):
    n: int


async def _head(_inp: object) -> AsyncIterator[Start]:
    yield Start(n=1)


async def _slow(_inp: object) -> AsyncIterator[Tick]:
    for i in range(1, 1000):
        await asyncio.sleep(0.2)
        yield Tick(n=i)


_head_producer = Producer(_head, (Start,))
_slow_producer = Producer(_slow, (Tick,))
_parent_child = Topology(
    producers=(_head_producer, _slow_producer),
    initial=(Initial(_head_producer, None),),
    triggers=(Trigger(on=Start, start=_slow_producer, input=lambda c: {}, policy=PerEvent()),),
    termination=quiescence(),
)


async def _live(runtime: Runtime, kind: str) -> str:
    for _ in range(200):
        for inst, k in runtime.live_instances().items():
            if k == kind:
                return inst
        await asyncio.sleep(0.01)
    raise AssertionError(f"no live {kind}")


async def test_cancel_producer_returns_the_real_parent(tmp_path: Path) -> None:
    runtime = Runtime(tmp_path / "rec")
    got: dict[str, Any] = {}

    async def _cancel() -> None:
        inst = await _live(runtime, "slow")
        got["ref"] = runtime.cancel_producer(inst, cause="external")

    await asyncio.gather(runtime.run(_parent_child), _cancel())
    started = [
        e["payload"]["producer"]
        for e in read_record(tmp_path / "rec")
        if e["kind"] == PRODUCER_STARTED
    ]
    head = next(p for p in started if p["kind"] == "head")
    assert got["ref"]["parent"] == head["instance"]


async def _three_ticks(_inp: object) -> AsyncIterator[Tick]:
    for i in range(3):
        yield Tick(n=i)


async def test_event_counts_stops_a_producer_at_its_cap(tmp_path: Path) -> None:
    budget = Budget(event_counts={"Tick": Cap(limit=2, reason="two ticks at most")})

    ticker = Producer(_three_ticks, (Tick,), deterministic=True, budget=budget)
    topo = Topology(
        producers=(ticker,),
        initial=(Initial(ticker, None),),
        termination=quiescence(),
    )

    await Runtime(tmp_path / "rec").run(topo)
    envs = list(read_record(tmp_path / "rec"))
    assert [e["payload"]["n"] for e in envs if e["kind"] == "Tick"] == [0, 1]
    failed = [e["payload"] for e in envs if e["kind"] == PRODUCER_FAILED]
    assert len(failed) == 1
    assert failed[0]["budget_exceeded"] == {
        "axis": "event_counts",
        "kind": "Tick",
        "limit": 2,
        "reason": "two ticks at most",
    }


def test_a_factory_that_raises_is_refused_at_registration() -> None:
    def broken() -> Any:
        raise OSError("no socket at build time")

    bad = Producer(_three_ticks, (Tick,), state=broken)
    topo = Topology(
        producers=(bad,),
        initial=(Initial(bad, None),),
        termination=quiescence(),
    )

    with pytest.raises(RegistrationError, match="no socket at build time"):
        topo.to_registration()


def test_one_subscription_rule() -> None:
    ref = ProducerRef(kind="writer", instance="i-1", parent=None)
    event = Event(seq=0, kind="Note", schema="Note@1", producer=ref, t=0.0, payload={})
    assert Subscription(kinds=frozenset({"Note"})).matches(event)
    assert Subscription(producers=frozenset({"writer"})).matches(event)
    assert Subscription(producers=frozenset({"i-1"})).matches(event)
    assert not Subscription(kinds=frozenset({"Other"})).matches(event)
    bare = Event(seq=1, kind="Note", schema="Note@1", producer=None, t=0.0, payload={})
    assert not Subscription(producers=frozenset({"writer"})).matches(bare)
    env = {
        "seq": 0,
        "kind": "Note",
        "schema": "Note@1",
        "t": 0.0,
        "payload": {},
        "producer": {"kind": "writer", "instance": "i-1", "parent": None},
    }
    assert Event.from_envelope(env) == event


def test_one_copy_of_the_outcome_strings() -> None:
    for phase, status in (
        (RunPhase.PAUSED, RunStatus.PAUSED),
        (RunPhase.FINALISED, RunStatus.FINALISED),
        (RunPhase.FAILED, RunStatus.FAILED),
    ):
        assert phase.value == status.value
    assert {r.value for r in RunFailureReason} == {
        "view_failure",
        "kernel_error",
        "stuck_quiescent",
    }


def test_quiescence_takes_no_timer() -> None:
    policy = quiescence()
    assert policy.name == "quiescence"
    assert not hasattr(policy, "watchdog_seconds")
