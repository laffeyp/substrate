# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Holds conformance checks 1 to 9 and the counter topology the checks share."""

from __future__ import annotations

import asyncio
import time
from collections.abc import AsyncIterator
from enum import StrEnum
from pathlib import Path
from typing import Any

from msgspec import Struct

from substrate.event.kinds import (
    PREDICATE_QUARANTINED,
    PRODUCER_COMPLETED,
    PRODUCER_EMITTED_INVALID,
    PRODUCER_FAILED,
    RUN_FINALISED,
    TERMINATION_MATCHED,
    TRIGGER_FIRED,
)
from substrate.bus.phase import RunStatus
from substrate.event.lifecycle import InvalidReason, ProducerFailed
from substrate.predicate.predicate import Predicate
from substrate.producer.input_producer import input_producer
from substrate.producer.producer import Producer
from substrate.producer.topology_producer import Export, topology_producer
from substrate.record.projections.divergence import first_divergence
from substrate.record.record_reader import read_record
from substrate.record.replay import replay
from substrate.termination.policy import Decision, TerminationPolicy, quiescence
from substrate.termination.recipes import threshold_count
from substrate.topology.runtime import Runtime
from substrate.topology.topology import Initial, Topology
from substrate.trigger import Ctx, Once, PerEvent, Trigger
from .result import CheckResult, Status


class CountReached(Struct, frozen=True):
    n: int


class FailReason(Struct, frozen=True):
    reason: str


async def _counter(_input: Any) -> AsyncIterator[CountReached]:
    for n in range(1, 4):
        yield CountReached(n=n)


COUNTER: Producer[Any, CountReached] = Producer(_counter, (CountReached,))
BASIC = Topology(
    producers=(COUNTER,),
    initial=(Initial(COUNTER, None),),
    termination=threshold_count(PRODUCER_COMPLETED, 1),
)


async def check_1_retry_enrichment(root: Path) -> CheckResult:
    async def failing(_input: Any) -> AsyncIterator[CountReached]:
        raise RuntimeError("boom")
        yield  # pragma: no cover

    async def retrier(inp: Any) -> AsyncIterator[CountReached]:
        yield CountReached(n=len(str(inp.get("reason", "") if hasattr(inp, "get") else "")))

    failing_p: Producer[Any, CountReached] = Producer(failing, (CountReached,))
    retry_p: Producer[Any, CountReached] = Producer(retrier, (CountReached,))
    on_fail: Trigger[ProducerFailed, Any] = Trigger(
        on=ProducerFailed,
        start=retry_p,
        input=lambda c: {"reason": c.event.error},
        policy=PerEvent(),
    )
    topo = Topology(
        producers=(failing_p, retry_p),
        triggers=(on_fail,),
        initial=(Initial(failing_p, None),),
        termination=quiescence(),
    )
    await topo.run(root)
    envs = list(read_record(root))
    failed = [e for e in envs if e["kind"] == PRODUCER_FAILED]
    fired = [
        e
        for e in envs
        if e["kind"] == TRIGGER_FIRED and e["payload"].get("trigger_id") == on_fail.id
    ]
    if failed and fired:
        failure_error = failed[0]["payload"].get("error", "")
        resolved = fired[0]["payload"].get("resolved_input") or {}
        if isinstance(resolved, dict) and resolved.get("reason") == failure_error and failure_error:
            return CheckResult(
                1,
                "Retry enrichment",
                Status.PASS,
                "retry firing's resolved input carried the failure reason from the same event",
            )
        return CheckResult(
            1,
            "Retry enrichment",
            Status.FAIL,
            f"firing did not carry the failure reason: {resolved!r}",
        )
    return CheckResult(1, "Retry enrichment", Status.FAIL, "no retry firing on ProducerFailed")


async def check_2_single_cascade(root: Path) -> CheckResult:
    class Part(StrEnum):
        DOUBLING = "doubling"

    async def doubler(inp: Any) -> AsyncIterator[CountReached]:
        yield CountReached(n=inp["n"] * 2)

    def is_first(context: Ctx[CountReached]) -> bool:
        return context.event.n == 1

    doubler_p: Producer[Any, CountReached] = Producer(doubler, (CountReached,))
    on_first: Trigger[CountReached, Any] = Trigger(
        on=CountReached,
        start=doubler_p,
        when=Predicate(is_first),
        input=lambda c: {"n": c.event.n},
        policy=Once(),
    )
    doubling = Topology(producers=(doubler_p,), triggers=(on_first,)).namespaced(Part.DOUBLING)
    (double,) = doubling.triggers
    topo = Topology(initial=BASIC.initial, termination=quiescence(), includes=(BASIC, doubling))
    await topo.run(root)
    envs = list(read_record(root))
    seqs = [e["seq"] for e in envs]
    fired = [
        e
        for e in envs
        if e["kind"] == TRIGGER_FIRED and e["payload"].get("trigger_id") == double.id
    ]
    if seqs == list(range(len(seqs))) and len(fired) == 1 and "input_sha256" in fired[0]["payload"]:
        return CheckResult(
            2, "Single legal cascade", Status.PASS, "dense seq; one firing; input hash recorded"
        )
    return CheckResult(
        2, "Single legal cascade", Status.FAIL, f"seqs={seqs[:5]}.. fired={len(fired)}"
    )


async def check_3_backpressure(root: Path) -> CheckResult:
    outside_counts = input_producer(CountReached)
    topo = Topology(
        producers=(outside_counts,),
        initial=BASIC.initial,
        termination=quiescence(),
        includes=(BASIC,),
    )
    runtime = Runtime(root, admission=1)

    async def count_from_outside() -> None:
        while not runtime.is_running():
            await asyncio.sleep(0)
        runtime.start_producer(Initial(outside_counts, CountReached(n=4)))

    async with asyncio.TaskGroup() as tasks:
        tasks.create_task(runtime.run(topo))
        tasks.create_task(count_from_outside())
    counted: dict[str, list[int]] = {}
    for e in read_record(root):
        if e["kind"] == "CountReached":
            counted.setdefault(e["producer"]["kind"], []).append(e["payload"]["n"])
    if counted == {COUNTER.kind: [1, 2, 3], outside_counts.kind: [4]}:
        return CheckResult(3, "Backpressure liveness", Status.PASS, "all emissions through bound-1")
    return CheckResult(3, "Backpressure liveness", Status.FAIL, "emissions lost under bound-1")


async def check_4_invalid_emission(root: Path) -> CheckResult:
    class Undeclared(Struct, frozen=True):
        x: int

    async def bad(_input: Any) -> AsyncIterator[Undeclared]:
        yield Undeclared(x=1)

    bad_p: Producer[Any, Any] = Producer(bad, (CountReached,))
    topo = Topology(
        producers=(bad_p,),
        initial=(Initial(bad_p, None),),
        termination=quiescence(),
    )
    await topo.run(root)
    envs = list(read_record(root))
    inv = [e for e in envs if e["kind"] == PRODUCER_EMITTED_INVALID]
    if (
        inv
        and inv[0]["payload"]["reason"] == InvalidReason.UNKNOWN_KIND
        and not any(e["kind"] == "Undeclared" for e in envs)
    ):
        return CheckResult(
            4, "Invalid-emission cascade", Status.PASS, "undeclared kind -> sequenced invalid event"
        )
    return CheckResult(4, "Invalid-emission cascade", Status.FAIL, "invalid emission not recorded")


async def check_5_quiescence(root: Path) -> CheckResult:
    result = await BASIC.run(root)
    envs = list(read_record(root))
    if result.status == RunStatus.FINALISED and envs[-1]["kind"] == RUN_FINALISED:
        return CheckResult(
            5, "Quiescence", Status.PASS, "logical-cooldown run finalised on quiescence"
        )
    return CheckResult(5, "Quiescence", Status.FAIL, f"status={result.status}")


async def check_6_replay_roundtrip(root: Path) -> CheckResult:
    outside_counts = input_producer(CountReached)
    topo = Topology(
        producers=(outside_counts,),
        initial=BASIC.initial,
        termination=BASIC.termination,
        includes=(BASIC,),
    )
    await topo.run(root, persistent=True)
    r2 = replay(root, level="2")
    if r2.mismatches:
        return CheckResult(
            6,
            "Replay round-trip",
            Status.FAIL,
            f"Level 2 (which SHIPS, not deferred) had {len(r2.mismatches)} mismatch(es): "
            f"first at seq {r2.mismatches[0].seq}",
        )
    await topo.resume(root, Initial(outside_counts, CountReached(n=0)))
    r2_runs = replay(root, level="2")
    if r2_runs.mismatches or r2_runs.decisions_verified != r2.decisions_verified + 1:
        return CheckResult(
            6,
            "Replay round-trip",
            Status.FAIL,
            f"Level 2 on the record's two runs verified {r2_runs.decisions_verified} decisions "
            f"with {len(r2_runs.mismatches)} mismatch(es); the first run alone verified "
            f"{r2.decisions_verified}",
        )
    try:
        replay(root, level="3b")
        return CheckResult(
            6, "Replay round-trip", Status.FAIL, "Level 3(b) unexpectedly did not defer"
        )
    except NotImplementedError:
        pass
    return CheckResult(
        6,
        "Replay round-trip",
        Status.DEFERRED,
        f"Level 2 PASSED ({r2.decisions_verified} decisions verified, on one run and on two); "
        f"Level 3(b) byte-identity deferred (spec amendment A1.1)",
    )


async def check_7_export_boundary(root: Path) -> CheckResult:
    class OuterTick(Struct, frozen=True):
        n: int

    inner_root = root.parent / "c7-inner"
    inner_run = topology_producer(
        BASIC,
        (Export(CountReached, OuterTick, lambda count: OuterTick(n=count.n)),),
        record_root=Path,
    )
    outer = Topology(
        producers=(inner_run,),
        initial=(Initial(inner_run, str(inner_root)),),
        termination=quiescence(),
    )
    await outer.run(root)
    outer_kinds = [e["kind"] for e in read_record(root)]
    crossed = [e for e in read_record(root) if e["kind"] == "OuterTick"]
    if crossed and "CountReached" not in outer_kinds:
        return CheckResult(
            7, "Export boundary", Status.PASS, "only mapped kinds crossed; inner kinds did not"
        )
    return CheckResult(7, "Export boundary", Status.FAIL, "boundary leaked or dropped mapped kinds")


async def check_8_quarantine(root: Path) -> CheckResult:
    def slow_pred(context: Any) -> bool:
        time.sleep(0.0005)
        return False

    noop_p: Producer[Any, CountReached] = Producer(_counter, (CountReached,), key="noop")
    slow: Trigger[CountReached, Any] = Trigger(
        on=CountReached,
        start=noop_p,
        when=Predicate(slow_pred),
        input=lambda c: None,
        policy=PerEvent(),
    )
    topo = Topology(
        producers=(COUNTER, noop_p),
        triggers=(slow,),
        initial=(Initial(COUNTER, None),),
        termination=TerminationPolicy(
            "escalate_on_quarantine",
            lambda c: (
                Decision.FINALISE_RUN if c.counts(PREDICATE_QUARANTINED) >= 1 else Decision.CONTINUE
            ),
        ),
    )
    await topo.run(root)
    envs = list(read_record(root))
    q = [e for e in envs if e["kind"] == PREDICATE_QUARANTINED]
    tm = [e for e in envs if e["kind"] == TERMINATION_MATCHED]
    quarantined_ok = bool(q) and q[0]["payload"]["reason"] == "budget" and q[0]["payload"]["k"] == 3
    escalated = bool(tm) and bool(q) and tm[0]["seq"] > q[0]["seq"]
    if quarantined_ok and escalated:
        return CheckResult(
            8,
            "Quarantine visibility",
            Status.PASS,
            "over-budget predicate quarantined after k=3; TerminationPolicy escalated on it",
        )
    return CheckResult(
        8,
        "Quarantine visibility",
        Status.FAIL,
        f"quarantine_ok={quarantined_ok} escalated={escalated}",
    )


async def check_9_determinism(root: Path) -> CheckResult:
    await BASIC.run(root)
    r_a = replay(root, level="1")
    r_b = replay(root, level="1")
    second = root.parent / "c9-b"
    await BASIC.run(second)
    if r_a.counts == r_b.counts and first_divergence(root, second) is None:
        return CheckResult(9, "Determinism", Status.PASS, "replay stable; two runs D-8-equivalent")
    return CheckResult(9, "Determinism", Status.FAIL, "replay or D-8 equivalence broken")
