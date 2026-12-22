# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests `Runtime.start_producer`: an outside Producer starts mid-run and fires its Trigger."""

from __future__ import annotations

import asyncio
import threading
from collections.abc import AsyncIterator

import pytest
from msgspec import Struct

from substrate.producer.input_producer import input_producer
from substrate.producer.producer import Producer
from substrate.record.record_reader import read_record
from substrate.termination.policy import quiescence
from substrate.topology.runtime import Runtime
from substrate.topology.topology import Initial, Topology
from substrate.trigger import PerEvent, Trigger


class Beat(Struct, frozen=True):
    n: int


class ExternalMark(Struct, frozen=True):
    label: str
    tier: str = ""


class MarkResponse(Struct, frozen=True):
    saw: str


async def _pulse(_inp: object) -> AsyncIterator[Beat]:
    for i in range(1, 5):
        await asyncio.sleep(0.1)
        yield Beat(n=i)


async def _respond(given: dict[str, str]) -> AsyncIterator[MarkResponse]:
    yield MarkResponse(saw=given["label"])


_MARK_INPUTS = input_producer(ExternalMark)


def _inject_topo() -> Topology:
    pulse = Producer(_pulse, (Beat,))
    responder = Producer(_respond, (MarkResponse,))
    return Topology(
        producers=(pulse, responder, _MARK_INPUTS),
        initial=(Initial(pulse, input=None),),
        triggers=(
            Trigger(
                on=ExternalMark,
                start=responder,
                input=lambda ctx: {"label": ctx.event.label},
                policy=PerEvent(),
            ),
        ),
        termination=quiescence(),
    )


@pytest.mark.asyncio
async def test_inject_event_lands_on_record_with_producer_null_and_fires_trigger(tmp_path):
    runtime = Runtime(tmp_path / "rec")

    async def _fire():
        while not runtime.is_running():
            await asyncio.sleep(0.01)
        runtime.start_producer(Initial(_MARK_INPUTS, ExternalMark(label="hello", tier="soft")))

    await asyncio.gather(runtime.run(_inject_topo()), _fire())

    envs = list(read_record(tmp_path / "rec"))
    marks = [e for e in envs if e["kind"] == "ExternalMark"]
    assert len(marks) == 1
    assert marks[0]["payload"] == {"label": "hello", "tier": "soft"}
    assert marks[0]["producer"]["kind"] == _MARK_INPUTS.kind
    responses = [e for e in envs if e["kind"] == "MarkResponse"]
    assert len(responses) == 1
    assert responses[0]["payload"]["saw"] == "hello"


@pytest.mark.asyncio
async def test_inject_event_cross_thread_via_call_soon_threadsafe(tmp_path):
    runtime = Runtime(tmp_path / "rec")

    async def _fire_from_worker():
        while not runtime.is_running():
            await asyncio.sleep(0.01)
        loop = asyncio.get_running_loop()

        def _worker():
            loop.call_soon_threadsafe(
                runtime.start_producer,
                Initial(_MARK_INPUTS, ExternalMark(label="from-thread")),
            )

        t = threading.Thread(target=_worker, daemon=True)
        t.start()
        t.join()

    await asyncio.gather(runtime.run(_inject_topo()), _fire_from_worker())

    envs = list(read_record(tmp_path / "rec"))
    marks = [e for e in envs if e["kind"] == "ExternalMark"]
    assert len(marks) == 1
    assert marks[0]["payload"]["label"] == "from-thread"


def test_inject_event_before_run_raises_runtimeerror(tmp_path):
    runtime = Runtime(tmp_path / "rec")
    with pytest.raises(RuntimeError, match="no live state"):
        runtime.start_producer(Initial(_MARK_INPUTS, ExternalMark(label="early")))
