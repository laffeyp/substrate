# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Runtime.inject_event — peer to cancel_producer on the daemon-facing surface.

Where cancel_producer stops a live Producer, inject_event records an external
decision on the run's record so triggers subscribed to its kind fire. The frame
appends with producer=null (externally supplied, same as the resume path in
_resume_bootstrap). This is the primitive Phase-8 item 7 uses to write
InterruptRequested onto a live session record; item 8's ToolProgress emission
uses the same primitive from the tool runner's worker thread.
"""

from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator
from typing import Any

import pytest
from msgspec import Struct

from substrate.kernel.log.record_reader import read_record
from substrate.kernel.runtime import Runtime
from substrate.kernel.trigger import PerEvent
from substrate.kernel.termination import quiescence
from substrate.kernel.topology import Initial, Topology
from substrate.kernel.producer import Producer
from substrate.kernel.trigger import Trigger
from substrate.kernel.registration import RegistrationError


class Beat(Struct, frozen=True):
    n: int


class ExternalMark(Struct, frozen=True):
    label: str
    tier: str = ""


class MarkResponse(Struct, frozen=True):
    saw: str


async def _pulse(_inp: object) -> AsyncIterator[Beat]:
    """A short-lived pulse producer keeps the run alive long enough for an
    external injection to reach the inbox, then completes so quiescence can
    finalise the run."""
    for i in range(1, 5):
        await asyncio.sleep(0.1)
        yield Beat(n=i)


async def _respond(inp: Any) -> AsyncIterator[MarkResponse]:
    label = inp.get("label", "") if hasattr(inp, "get") else ""
    yield MarkResponse(saw=label)


def _inject_topo() -> Any:
    """A pulse producer holds the run open ~0.4s; a trigger fires a response
    producer whenever an ExternalMark envelope lands. Quiescence finalises the
    run once both producers complete and the inbox drains."""

    pulse = Producer(_pulse, (Beat,))
    responder = Producer(_respond, (MarkResponse,))
    return Topology(
        producers=(pulse, responder),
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
        external=(ExternalMark,),
    )


@pytest.mark.asyncio
async def test_inject_event_lands_on_record_with_producer_null_and_fires_trigger(tmp_path):
    runtime = Runtime(tmp_path / "rec")

    async def _fire():
        await asyncio.sleep(0.2)
        runtime.inject_event(ExternalMark(label="hello", tier="soft"))

    await asyncio.gather(runtime.run(_inject_topo()), _fire())

    envs = list(read_record(tmp_path / "rec"))
    marks = [e for e in envs if e["kind"] == "ExternalMark"]
    assert len(marks) == 1
    assert marks[0]["payload"] == {"label": "hello", "tier": "soft"}
    # producer=null: the frame is externally-supplied, not Producer-emitted.
    assert marks[0].get("producer") is None
    # The trigger fired: MarkResponse landed carrying the injected label.
    responses = [e for e in envs if e["kind"] == "MarkResponse"]
    assert len(responses) == 1
    assert responses[0]["payload"]["saw"] == "hello"


def test_inject_event_refuses_a_reserved_substrate_kind(tmp_path):
    """type(event).__name__ starting with 'substrate.' is refused — a caller
    cannot forge a lifecycle frame. The check runs before any run state is
    consulted, so this test does not need a live runtime."""

    class _ForgedLifecycle(Struct, frozen=True):
        pass

    _ForgedLifecycle.__name__ = "substrate.ProducerStarted"

    runtime = Runtime(tmp_path / "rec")
    # The reserved-kind check runs before the "no live state" check would fire,
    # so this raises RegistrationError, not RuntimeError.
    with pytest.raises(RegistrationError, match="reserved"):
        runtime.inject_event(_ForgedLifecycle())


@pytest.mark.asyncio
async def test_inject_event_cross_thread_via_call_soon_threadsafe(tmp_path):
    import threading

    runtime = Runtime(tmp_path / "rec")

    async def _await_live() -> None:
        # Wait until the run is live.
        while not runtime.is_running():
            await asyncio.sleep(0.01)

    async def _fire_from_worker():
        await _await_live()
        loop = asyncio.get_running_loop()

        def _worker():
            loop.call_soon_threadsafe(runtime.inject_event, ExternalMark(label="from-thread"))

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
        runtime.inject_event(ExternalMark(label="early"))
