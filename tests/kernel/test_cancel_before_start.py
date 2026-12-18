# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that a Producer cancelled before it starts is recorded and its run still ends."""

from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator
from pathlib import Path

import pytest

from substrate.testing_support import runtime_faults
from msgspec import Struct

from substrate.event.kinds import PRODUCER_CANCELLED, PRODUCER_STARTED, RUN_FINALISED
from substrate.record.record_reader import read_record
from substrate.producer.definition import Producer
from substrate.runtime.execution import Runtime
from substrate.topology.definition import Initial, Topology
from substrate.termination.policy import quiescence


class Tick(Struct, frozen=True):
    n: int


async def _ticks(_inp: object) -> AsyncIterator[Tick]:
    yield Tick(n=1)


_tick = Producer(_ticks, (Tick,))
_tick_topo = Topology(
    producers=(_tick,),
    initial=(Initial(_tick, input=None),),
    termination=quiescence(),
)


@pytest.fixture
def cancel_on_creation(monkeypatch: pytest.MonkeyPatch) -> set[str]:
    return runtime_faults.cancel_on_creation(monkeypatch)


def test_a_run_whose_producer_is_cancelled_before_it_starts_ends(
    tmp_path: Path, cancel_on_creation: set[str]
) -> None:
    cancel_on_creation.add(_tick.kind)

    result = asyncio.run(asyncio.wait_for(Runtime(tmp_path / "rec").run(_tick_topo), timeout=10))
    assert result.status == "finalised"
    events = list(read_record(tmp_path / "rec"))
    kinds = [e["kind"] for e in events]
    assert "Tick" not in kinds
    (started,) = [e for e in events if e["kind"] == PRODUCER_STARTED]
    (cancelled,) = [e for e in events if e["kind"] == PRODUCER_CANCELLED]
    assert started["seq"] < cancelled["seq"]
    assert cancelled["payload"]["producer"] == started["payload"]["producer"]
    assert cancelled["payload"]["cause"] == "external"
    assert cancelled["payload"]["caller"] == "test:bootstrap-esc"
    assert kinds[-1] == RUN_FINALISED


def test_a_producer_that_ran_records_what_it_did_before(tmp_path: Path) -> None:
    asyncio.run(Runtime(tmp_path / "rec").run(_tick_topo))
    kinds = [e["kind"] for e in read_record(tmp_path / "rec")]
    assert kinds.count(PRODUCER_STARTED) == 1 and "Tick" in kinds
    assert PRODUCER_CANCELLED not in kinds
