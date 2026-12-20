# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests what becomes of a Producer's body when the run stops taking its events."""

from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator
from pathlib import Path

import pytest
from msgspec import Struct

from substrate import Initial, Producer, Runtime, Topology, Trigger, read_record
from substrate.event.lifecycle import ProducerCancelled


class Tick(Struct, frozen=True):
    number: int


class Looked(Struct, frozen=True):
    closings: int


async def _look(closings: int) -> AsyncIterator[Looked]:
    yield Looked(closings)


@pytest.mark.asyncio
async def test_a_body_cancelled_while_its_event_waits_is_closed_before_its_end_is_recorded(
    tmp_path: Path,
) -> None:
    given: list[int] = []
    closed: list[int] = []

    async def flood(_given: object) -> AsyncIterator[Tick]:
        try:
            while True:
                given.append(len(given))
                yield Tick(given[-1])
        finally:
            closed.append(given[-1])

    flooding = Producer(flood, (Tick,))
    looking = Producer(_look, (Looked,))
    topology = Topology(
        producers=(flooding, looking),
        triggers=(Trigger(on=ProducerCancelled, start=looking, input=lambda _: len(closed)),),
        initial=(Initial(flooding, None),),
    )
    runtime = Runtime(tmp_path, admission=1)

    running = asyncio.create_task(runtime.run(topology))
    async with asyncio.timeout(10):
        while not given:
            await asyncio.sleep(0)
        runtime.cancel_producer(next(iter(runtime.live_instances())))
        await running

    looks = [event["payload"] for event in read_record(tmp_path) if event["kind"] == "Looked"]
    assert looks == [{"closings": 1}]
