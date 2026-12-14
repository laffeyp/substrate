# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Sprint 217c — Runtime.cancel_producer(instance) with the v0.3 provenance annotation.

Nine tests covering the primitive contract:

  1. Cancel a running producer by instance → ProducerRef returned; ProducerCancelled
     lands with cause="external", caller="test".
  2. Cross-thread cancel via loop.call_soon_threadsafe → same envelope shape.
  3. Cancel on an unknown instance → None; no envelope.
  4. Cancel on an already-done instance → None; no envelope.
  5. Cancel a wait_for-wrapped producer (wall budget) → CancelledError propagates cleanly;
     ProducerCancelled carries cause="external", NOT error="budget_exceeded".
  6. Policy path (`_cancel_others`) writes cause="policy", caller=<policy name>.
  7. Topology WITH a park-on-interrupt ProducerCancelled subscriber → Park fires,
     pause_await_input pauses.
  8. Topology WITHOUT any ProducerCancelled subscriber → run ends cleanly at
     quiescence; RunFinalised lands.
  9. Cancel called before Runtime.run/.resume → RuntimeError.
"""

from __future__ import annotations

import asyncio
import threading
from collections.abc import AsyncIterator
from typing import Any

import pytest
from msgspec import Struct

from substrate.record.record_reader import read_record
from substrate.runtime.execution import Runtime
from substrate.topology.registration import Budget, Cap
from substrate.trigger import PerEvent
from substrate.termination.recipes import any_of, cancel_all_others, pause_await_input
from substrate.termination.policy import quiescence
from substrate._support.kinds import PRODUCER_CANCELLED, RUN_FINALISED
from substrate.topology.definition import Initial, Topology
from substrate.producer.definition import Producer
from substrate.trigger import Trigger
from substrate.runtime.lifecycle_events import ProducerCancelled


class Tick(Struct, frozen=True):
    n: int


class Park(Struct, frozen=True):
    reason: str


async def _slow(_inp: object) -> AsyncIterator[Tick]:
    for i in range(1, 1000):
        await asyncio.sleep(0.5)
        yield Tick(n=i)


def _slow_topo() -> Topology:

    slow = Producer(_slow, (Tick,))
    return Topology(
        producers=(slow,),
        initial=(Initial(slow, input=None),),
        termination=quiescence(),
    )


def _park_on_cancel_topo() -> Topology:

    async def _park(inp: Any) -> AsyncIterator[Park]:
        reason = str(inp.get("reason", "unknown")) if hasattr(inp, "get") else "unknown"
        yield Park(reason=reason)

    slow = Producer(_slow, (Tick,))
    park = Producer(_park, (Park,))
    return Topology(
        producers=(slow, park),
        initial=(Initial(slow, input=None),),
        triggers=(
            Trigger(
                on=ProducerCancelled,
                start=park,
                input=lambda ctx: {"reason": "interrupted"},
                policy=PerEvent(),
            ),
        ),
        termination=any_of(
            pause_await_input(
                when=lambda tctx: tctx.event is not None and tctx.event.kind == "Park",
                resume_condition="UserMessage",
            ),
            quiescence(),
        ),
        external=(ProducerCancelled,),
    )


def _live_instance(runtime: Runtime, kind: str) -> str | None:
    for inst, k in runtime.live_instances().items():
        if k == kind:
            return inst
    return None


@pytest.mark.asyncio
async def test_cancel_producer_records_cause_and_caller(tmp_path):
    runtime = Runtime(tmp_path / "rec")
    cancelled: dict[str, Any] = {}

    async def _fire_cancel():
        await asyncio.sleep(0.2)
        inst = _live_instance(runtime, "slow")
        cancelled["ref"] = runtime.cancel_producer(inst, cause="external", caller="test")

    await asyncio.gather(runtime.run(_slow_topo()), _fire_cancel())

    ref = cancelled["ref"]
    assert ref is not None
    assert ref["kind"] == "slow"
    assert ref["instance"]

    envs = list(read_record(tmp_path / "rec"))
    cancelled_envs = [e for e in envs if e["kind"] == PRODUCER_CANCELLED]
    assert len(cancelled_envs) == 1
    payload = cancelled_envs[0]["payload"]
    assert payload["producer"]["kind"] == "slow"
    assert payload["cause"] == "external"
    assert payload["caller"] == "test"


@pytest.mark.asyncio
async def test_cancel_producer_cross_thread_via_call_soon_threadsafe(tmp_path):
    import time
    from functools import partial

    runtime = Runtime(tmp_path / "rec")
    loop = asyncio.get_running_loop()
    fired = threading.Event()

    def _worker() -> None:
        for _ in range(500):
            if runtime.is_running():
                inst = _live_instance(runtime, "slow")
                if inst is not None:
                    loop.call_soon_threadsafe(
                        partial(
                            runtime.cancel_producer,
                            inst,
                            cause="external",
                            caller="worker-thread",
                        )
                    )
                    fired.set()
                    return
            time.sleep(0.01)

    t = threading.Thread(target=_worker, daemon=True)
    t.start()
    await runtime.run(_slow_topo())
    t.join(timeout=2)
    assert fired.is_set(), "worker thread never found a live slow instance"

    envs = list(read_record(tmp_path / "rec"))
    cancelled_envs = [e for e in envs if e["kind"] == PRODUCER_CANCELLED]
    assert len(cancelled_envs) == 1
    payload = cancelled_envs[0]["payload"]
    assert payload["cause"] == "external"
    assert payload["caller"] == "worker-thread"


@pytest.mark.asyncio
async def test_cancel_producer_unknown_instance_returns_none(tmp_path):
    runtime = Runtime(tmp_path / "rec")
    seen: dict[str, Any] = {}

    async def _probe():
        await asyncio.sleep(0.2)
        seen["ref"] = runtime.cancel_producer("does-not-exist")
        real_inst = _live_instance(runtime, "slow")
        runtime.cancel_producer(real_inst, caller="cleanup")

    await asyncio.gather(runtime.run(_slow_topo()), _probe())
    assert seen["ref"] is None

    envs = list(read_record(tmp_path / "rec"))
    cancelled_envs = [e for e in envs if e["kind"] == PRODUCER_CANCELLED]
    assert len(cancelled_envs) == 1


@pytest.mark.asyncio
async def test_cancel_producer_already_done_returns_none(tmp_path):
    runtime = Runtime(tmp_path / "rec")
    outcome: dict[str, Any] = {}

    async def _cancel_twice():
        await asyncio.sleep(0.2)
        inst = _live_instance(runtime, "slow")
        outcome["first"] = runtime.cancel_producer(inst, caller="first")
        await asyncio.sleep(0.3)
        outcome["second"] = runtime.cancel_producer(inst, caller="second")

    await asyncio.gather(runtime.run(_slow_topo()), _cancel_twice())
    assert outcome["first"] is not None
    assert outcome["second"] is None

    envs = list(read_record(tmp_path / "rec"))
    cancelled_envs = [e for e in envs if e["kind"] == PRODUCER_CANCELLED]
    assert len(cancelled_envs) == 1


@pytest.mark.asyncio
async def test_cancel_producer_composes_with_wait_for_budget(tmp_path):
    runtime = Runtime(tmp_path / "rec")

    slow = Producer(_slow, (Tick,), budget=Budget(wall_seconds=Cap(limit=10.0, reason="cap")))
    topo = Topology(
        producers=(slow,),
        initial=(Initial(slow, input=None),),
        termination=quiescence(),
    )

    async def _fire():
        await asyncio.sleep(0.2)
        inst = _live_instance(runtime, "slow")
        runtime.cancel_producer(inst, caller="race-test")

    await asyncio.gather(runtime.run(topo), _fire())

    envs = list(read_record(tmp_path / "rec"))
    cancelled_envs = [e for e in envs if e["kind"] == PRODUCER_CANCELLED]
    failed_envs = [e for e in envs if e["kind"] == "substrate.ProducerFailed"]
    assert len(cancelled_envs) == 1
    assert len(failed_envs) == 0
    assert cancelled_envs[0]["payload"]["cause"] == "external"


@pytest.mark.asyncio
async def test_cancel_others_policy_writes_cause_policy(tmp_path):
    runtime = Runtime(tmp_path / "rec")

    class Winner(Struct, frozen=True):
        pass

    async def _win(_inp: object) -> AsyncIterator[Winner]:
        await asyncio.sleep(0.3)
        yield Winner()

    async def _loser(_inp: object) -> AsyncIterator[Tick]:
        for i in range(1, 1000):
            await asyncio.sleep(0.5)
            yield Tick(n=i)

    winner = Producer(_win, (Winner,))
    loser = Producer(_loser, (Tick,))
    topo = Topology(
        producers=(winner, loser),
        initial=(Initial(winner, input=None), Initial(loser, input=None)),
        termination=any_of(
            cancel_all_others(
                when=lambda tctx: tctx.event is not None and tctx.event.kind == "Winner"
            ),
            quiescence(),
        ),
    )

    await runtime.run(topo)

    envs = list(read_record(tmp_path / "rec"))
    cancelled_envs = [e for e in envs if e["kind"] == PRODUCER_CANCELLED]
    assert len(cancelled_envs) >= 1
    for env in cancelled_envs:
        assert env["payload"]["cause"] == "policy"
        assert env["payload"]["caller"]


@pytest.mark.asyncio
async def test_cancel_producer_with_park_subscriber_pauses_run(tmp_path):
    runtime = Runtime(tmp_path / "rec", persistent=True)

    async def _fire():
        await asyncio.sleep(0.2)
        inst = _live_instance(runtime, "slow")
        runtime.cancel_producer(inst, caller="test")

    result, _ = await asyncio.gather(runtime.run(_park_on_cancel_topo()), _fire())
    assert result.status == "paused"

    envs = list(read_record(tmp_path / "rec"))
    kinds = [e["kind"] for e in envs]
    assert PRODUCER_CANCELLED in kinds
    assert "Park" in kinds


@pytest.mark.asyncio
async def test_cancel_producer_without_subscriber_ends_at_quiescence(tmp_path):
    runtime = Runtime(tmp_path / "rec")

    async def _fire():
        await asyncio.sleep(0.2)
        inst = _live_instance(runtime, "slow")
        runtime.cancel_producer(inst, caller="test")

    result, _ = await asyncio.gather(runtime.run(_slow_topo()), _fire())
    assert result.status == "finalised"

    envs = list(read_record(tmp_path / "rec"))
    assert any(e["kind"] == PRODUCER_CANCELLED for e in envs)
    assert envs[-1]["kind"] == RUN_FINALISED


def test_cancel_producer_before_run_raises(tmp_path):
    runtime = Runtime(tmp_path / "rec")
    with pytest.raises(RuntimeError, match="before Runtime"):
        runtime.cancel_producer("any")
