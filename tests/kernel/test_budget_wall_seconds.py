# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Sprint 199 + 199a: kernel enforcement of `Budget.wall_seconds`, structured payload.

A producer_kind that declares `Budget(wall_seconds=Cap(limit=..., reason=...))` and whose
Producer runs longer than `limit` seconds trips the enforcement site inside
`Runtime._producer_task`. The async-for consumer wraps in `asyncio.wait_for`; on TimeoutError
the emitter writes `substrate.ProducerFailed` with:

    payload = {
        "producer": ref,
        "error": "budget_exceeded",          # short human tag
        "budget_exceeded": {                   # typed discrimination block
            "axis": "wall_seconds",
            "limit": <float>,
            "reason": <str from cap.reason>,
        },
    }

Downstream readers check `payload.get("budget_exceeded")` — a typed dict with three fields,
not a string prefix. Sprint 199a fold closed the KIT_DIARY 44 gap by replacing the interim
string wire form with this structured shape."""

from __future__ import annotations

import asyncio
import warnings

from msgspec import Struct

from substrate.record.record_reader import read_record
from substrate.runtime.execution import Runtime
from substrate.topology.registration import Budget, Cap
from substrate.termination.policy import quiescence
from substrate.testing_support.assertions import assert_event, assert_no_event
from substrate.topology.definition import Initial, Topology
from substrate.producer.definition import Producer
from substrate.runtime.producer_supervisor import (
    BUDGET_EXCEEDED_AXIS_WALL_SECONDS,
    BUDGET_EXCEEDED_ERROR_TAG,
)


class _Tick(Struct, frozen=True):
    n: int


async def _sleeper_1s(_inp):
    await asyncio.sleep(1.0)
    yield _Tick(n=1)


async def _fast_tick(_inp):
    yield _Tick(n=1)


def _topology_with_wall_cap(cap_s: float, reason: str) -> Topology:
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", UserWarning)
        sleeper = Producer(
            _sleeper_1s,
            (_Tick,),
            budget=Budget(wall_seconds=Cap(limit=cap_s, reason=reason)),
        )
    return Topology(
        producers=(sleeper,),
        initial=(Initial(sleeper, None),),
        termination=quiescence(),
    )


def _topology_no_budget() -> Topology:
    fast = Producer(_fast_tick, (_Tick,))
    return Topology(
        producers=(fast,),
        initial=(Initial(fast, None),),
        termination=quiescence(),
    )


async def test_wall_seconds_cap_trips_and_emits_typed_producer_failed(tmp_path):
    topo = _topology_with_wall_cap(0.1, "test-cap")
    result = await Runtime(tmp_path / "run").run(topo)
    assert result.status == "finalised"
    failed = assert_event(tmp_path / "run", "substrate.ProducerFailed")
    assert failed["payload"]["error"] == BUDGET_EXCEEDED_ERROR_TAG
    block = failed["payload"]["budget_exceeded"]
    assert block["axis"] == BUDGET_EXCEEDED_AXIS_WALL_SECONDS
    assert block["limit"] == 0.1
    assert block["reason"] == "test-cap"
    assert_no_event(tmp_path / "run", "substrate.ProducerCompleted")


async def test_producer_failed_without_budget_breach_has_no_budget_exceeded_block(tmp_path):

    class _Boom(RuntimeError):
        pass

    async def _bugger(_inp):
        raise _Boom("bug")
        yield

    bugger = Producer(_bugger, (_Tick,))
    topo = Topology(
        producers=(bugger,),
        initial=(Initial(bugger, None),),
        termination=quiescence(),
    )

    await Runtime(tmp_path / "run").run(topo)
    failed = assert_event(tmp_path / "run", "substrate.ProducerFailed")
    assert "budget_exceeded" not in failed["payload"], (
        "producer bug must not carry the budget_exceeded block"
    )
    assert failed["payload"]["error"] != BUDGET_EXCEEDED_ERROR_TAG


async def test_wall_seconds_cap_below_producer_runtime_does_not_trip(tmp_path):
    topo = _topology_with_wall_cap(10.0, "generous")
    result = await Runtime(tmp_path / "run").run(topo)
    assert result.status == "finalised"
    assert_event(tmp_path / "run", "substrate.ProducerCompleted")
    assert_no_event(tmp_path / "run", "substrate.ProducerFailed")


async def test_no_budget_declared_bypasses_wall_enforcement(tmp_path):
    topo = _topology_no_budget()
    result = await Runtime(tmp_path / "run").run(topo)
    assert result.status == "finalised"
    assert_event(tmp_path / "run", "substrate.ProducerCompleted")
    assert_no_event(tmp_path / "run", "substrate.ProducerFailed")


def test_declaring_only_wall_seconds_no_longer_warns():
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        wall_only = Producer(
            _fast_tick, (_Tick,), budget=Budget(wall_seconds=Cap(limit=30.0, reason="test"))
        )
        Topology(producers=(wall_only,), initial=(Initial(wall_only, None),)).to_registration()
    budget_warnings = [
        w for w in caught if "Budget" in str(w.message) and issubclass(w.category, UserWarning)
    ]
    assert not budget_warnings, (
        f"wall_seconds-only Budget should not warn after Sprint 199; got {budget_warnings}"
    )


def test_declaring_event_counts_does_not_warn():
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        counted = Producer(
            _fast_tick,
            (_Tick,),
            budget=Budget(event_counts={"_Tick": Cap(limit=10, reason="test")}),
        )
        Topology(producers=(counted,), initial=(Initial(counted, None),)).to_registration()
    matching = [
        w
        for w in caught
        if "event_counts" in str(w.message) and issubclass(w.category, UserWarning)
    ]
    assert not matching, [str(w.message) for w in matching]


async def test_read_record_carries_typed_error(tmp_path):
    topo = _topology_with_wall_cap(0.1, "record-check")
    await Runtime(tmp_path / "run").run(topo)
    failed = [e for e in read_record(tmp_path / "run") if e["kind"] == "substrate.ProducerFailed"]
    assert len(failed) == 1
    assert failed[0]["payload"]["error"] == BUDGET_EXCEEDED_ERROR_TAG
    block = failed[0]["payload"]["budget_exceeded"]
    assert block["axis"] == BUDGET_EXCEEDED_AXIS_WALL_SECONDS
    assert block["limit"] == 0.1
    assert block["reason"] == "record-check"
