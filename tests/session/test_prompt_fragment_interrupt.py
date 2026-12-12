# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""interrupt fragment source — Phase 8 item 7 tests.

Verifies:
 - Injecting an InterruptRequested envelope onto a live session record fires
   the interrupt_fragment_producer, which emits exactly one PromptFragment
   (source="interrupt", precedence=95, provenance carries tier + source).
 - InterruptRequested lands on the record with producer=null (externally
   supplied via Runtime.inject_event).
 - When no interrupt is injected, no interrupt fragment appears — the
   producer is quiet by default.
"""

from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator
from typing import Any

from msgspec import Struct

from substrate.kernel.log.record_reader import read_record
from substrate.kernel.runtime import Runtime
from substrate.kernel.trigger import PerEvent
from substrate.kernel.termination import quiescence
from substrate.kernel.topology import Initial, Topology
from substrate.kernel.producer import Producer
from substrate.kernel.trigger import Trigger
from substrate.session import InterruptRequested, PromptFragment
from substrate.session.interrupt_fragment_producer import (
    interrupt_fragment_producer_factory,
)


class Beat(Struct, frozen=True):
    n: int


async def _pulse(_inp: object) -> AsyncIterator[Beat]:
    for i in range(1, 5):
        await asyncio.sleep(0.05)
        yield Beat(n=i)


def _minimal_interrupt_topology() -> Topology:
    """A pulse producer holds the run open long enough for an external
    injection; the emit-interrupt-fragment trigger fires the interrupt
    fragment producer on any InterruptRequested envelope; quiescence
    finalises once both settle."""

    pulse = Producer(_pulse, (Beat,))
    interrupt_fragment: Producer[Any, Any] = Producer(
        interrupt_fragment_producer_factory()(), (PromptFragment,), deterministic=True
    )
    return Topology(
        producers=(pulse, interrupt_fragment),
        initial=(Initial(pulse, input=None),),
        triggers=(
            Trigger(
                on=InterruptRequested,
                start=interrupt_fragment,
                input=lambda c: {"tier": c.event.tier, "source": c.event.source},
                policy=PerEvent(),
            ),
        ),
        termination=quiescence(),
        external=(InterruptRequested,),
    )


def test_injected_interrupt_produces_a_fragment_with_the_directive(tmp_path):
    """inject_event(InterruptRequested) writes the envelope with
    producer=null and fires the interrupt_fragment_producer, which
    emits one PromptFragment(source="interrupt")."""

    async def _run() -> None:
        runtime = Runtime(tmp_path / "rec")

        async def _fire() -> None:
            await asyncio.sleep(0.1)
            runtime.inject_event(
                InterruptRequested(
                    session_id="s_test",
                    tier="soft",
                    source="test:injection",
                )
            )

        await asyncio.gather(runtime.run(_minimal_interrupt_topology()), _fire())

    asyncio.run(_run())
    envs = list(read_record(tmp_path / "rec"))

    marks = [e for e in envs if e.get("kind") == "InterruptRequested"]
    assert len(marks) == 1, f"expected 1 InterruptRequested envelope, got {len(marks)}"
    assert marks[0].get("producer") is None
    assert marks[0]["payload"] == {
        "session_id": "s_test",
        "tier": "soft",
        "source": "test:injection",
    }

    fragments = [
        e
        for e in envs
        if e.get("kind") == "PromptFragment" and e["payload"].get("source") == "interrupt"
    ]
    assert len(fragments) == 1, f"expected 1 interrupt fragment, got {len(fragments)}"
    payload = fragments[0]["payload"]
    assert payload["precedence"] == 95
    assert payload["provenance"]["tier"] == "soft"
    assert payload["provenance"]["source"] == "test:injection"
    assert "user requested an interrupt" in payload["text"].lower()


def test_no_injection_yields_no_interrupt_fragment(tmp_path):
    """Without an InterruptRequested envelope the fragment producer
    stays quiet — the emit-interrupt-fragment trigger only fires on
    the injected kind."""

    async def _run() -> None:
        runtime = Runtime(tmp_path / "rec")
        await runtime.run(_minimal_interrupt_topology())

    asyncio.run(_run())
    envs = list(read_record(tmp_path / "rec"))
    interrupt_fragments = [
        e
        for e in envs
        if e.get("kind") == "PromptFragment" and e["payload"].get("source") == "interrupt"
    ]
    assert len(interrupt_fragments) == 0
