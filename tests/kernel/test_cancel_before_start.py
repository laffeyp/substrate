# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""K354: a producer cancelled before it starts is recorded, and its run goes on.

The runtime counts a producer in flight when it creates its task, and the count falls only when
the producer's end frame is recorded. A task cancelled before its first step never runs its body,
so it wrote neither `ProducerStarted` nor `ProducerCancelled`: the count stayed up and the run
never ended. An Esc during a session turn's bootstrap does this — the cancel waits in the loop's
queue behind the bootstrap and runs before the new model task's first step (research
`RESEARCH-2026-11-18-core-stalls.md`). These tests put the cancel at that point: right after the
run creates the task, before the task runs.
"""

from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator, Iterator
from pathlib import Path

import pytest
from msgspec import Struct

from substrate.kernel.constants import PRODUCER_CANCELLED, PRODUCER_STARTED, RUN_FINALISED
from substrate.kernel.log.record import read_record
from substrate.kernel.producer import Producer
from substrate.kernel.runtime import Runtime
from substrate.kernel.topology import Initial, Topology
from substrate.termination import quiescence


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
def cancel_on_creation(monkeypatch: pytest.MonkeyPatch) -> Iterator[set[str]]:
    """Cancel every new task of the kinds put in the returned set the moment the run creates it,
    as a cancel queued during a bootstrap does."""
    kinds: set[str] = set()
    flush = Runtime._flush_scheduled

    def flush_then_cancel(self: Runtime) -> None:
        before = set(self.live_instances())
        flush(self)
        for inst in set(self.live_instances()) - before:
            if self.live_instances().get(inst) in kinds:
                self.cancel_producer(inst, cause="external", caller="test:bootstrap-esc")

    monkeypatch.setattr(Runtime, "_flush_scheduled", flush_then_cancel)
    yield kinds


def test_a_run_whose_producer_is_cancelled_before_it_starts_ends(
    tmp_path: Path, cancel_on_creation: set[str]
) -> None:
    cancel_on_creation.add(_tick.kind)

    result = asyncio.run(asyncio.wait_for(Runtime(tmp_path / "rec").run(_tick_topo), timeout=10))
    assert result.status == "finalised"
    events = list(read_record(tmp_path / "rec"))
    kinds = [e["kind"] for e in events]
    assert "Tick" not in kinds  # the body never ran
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
