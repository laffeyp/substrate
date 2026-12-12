# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""A Producer whose own code raises TimeoutError fails like any other Producer.

asyncio.TimeoutError IS the builtin TimeoutError on 3.11+. The runtime caught it for the wall
budget and asserted a budget existed, so a socket or urllib timeout in a Producer without a
budget raised AssertionError: no ProducerFailed was recorded and the run never quiesced (lens
audit F014, reproduced by scratchpad/probe_runtime.py: the record stopped at ProducerStarted and
the run was alive at 15 s). With a budget, the same timeout was reported as a budget breach.
"""

from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator
from pathlib import Path

from msgspec import Struct

from substrate.kernel.kinds import PRODUCER_FAILED
from substrate.kernel.log.record_reader import read_record
from substrate.kernel.runtime import Runtime
from substrate.kernel.registration import Budget, Cap
from substrate.kernel.termination import quiescence
from substrate.kernel.topology import Initial, Topology
from substrate.kernel.producer import Producer


class Never(Struct, frozen=True):
    n: int


async def _times_out(_inp: object) -> AsyncIterator[Never]:
    raise TimeoutError("read timed out")  # what urllib / socket raise
    yield Never(n=0)  # pragma: no cover — makes this an async generator


def _topology(budget: Budget | None) -> Topology:
    fetcher = Producer(_times_out, (Never,), deterministic=True, budget=budget)
    return Topology(
        producers=(fetcher,),
        initial=(Initial(fetcher, input={}),),
        termination=quiescence(),
    )


def _failed(root: Path) -> list[dict]:
    return [e for e in read_record(root) if e["kind"] == PRODUCER_FAILED]


async def test_a_timeout_without_a_budget_is_an_ordinary_failure(tmp_path: Path) -> None:
    root = tmp_path / "run"
    await asyncio.wait_for(Runtime(root).run(_topology(None)), timeout=10)
    failed = _failed(root)
    assert len(failed) == 1
    assert "read timed out" in failed[0]["payload"]["error"]
    assert "budget_exceeded" not in failed[0]["payload"]


async def test_a_timeout_inside_a_budget_is_not_a_budget_breach(tmp_path: Path) -> None:
    root = tmp_path / "run"
    budget = Budget(wall_seconds=Cap(limit=30.0, reason="wall cap"))
    await asyncio.wait_for(Runtime(root).run(_topology(budget)), timeout=10)
    failed = _failed(root)
    assert len(failed) == 1
    assert "read timed out" in failed[0]["payload"]["error"]
    assert "budget_exceeded" not in failed[0]["payload"]
