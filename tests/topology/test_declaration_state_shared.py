# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that a Producer state factory gives one body per run, shared across its firings."""

from __future__ import annotations

from collections.abc import AsyncIterator
from pathlib import Path

from msgspec import Struct

from substrate.producer.producer import Body, Producer
from substrate.record.record_reader import read_record
from substrate.topology.topology import Initial, Topology


class Tick(Struct, frozen=True):
    n: int


def _counting_body() -> Body[None, Tick]:
    fired = 0

    async def count_firings(_input: None) -> AsyncIterator[Tick]:
        nonlocal fired
        fired += 1
        yield Tick(n=fired)

    return count_firings


_COUNTER = Producer(_counting_body(), (Tick,), state=_counting_body)
_FIRED_TWICE = Topology(
    producers=(_COUNTER,), initial=(Initial(_COUNTER, None), Initial(_COUNTER, None))
)


async def _ticks_of_a_run(root: Path) -> list[int]:
    await _FIRED_TWICE.run(root)
    return [frame["payload"]["n"] for frame in read_record(root) if frame["kind"] == "Tick"]


async def test_state_body_is_shared_across_firings_within_one_run(tmp_path: Path) -> None:
    assert await _ticks_of_a_run(tmp_path) == [1, 2]


async def test_state_body_is_fresh_across_runs(tmp_path: Path) -> None:
    first = await _ticks_of_a_run(tmp_path / "first")
    second = await _ticks_of_a_run(tmp_path / "second")

    assert first == second == [1, 2]
