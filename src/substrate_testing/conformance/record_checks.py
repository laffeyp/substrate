# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Holds conformance checks 10 to 17, from the lock on a record to a failed input build."""

from __future__ import annotations

import time
from collections.abc import AsyncIterator
from pathlib import Path
from typing import Any

from substrate.event.kinds import INPUT_BUILD_FAILED, PRODUCER_COMPLETED, PRODUCER_STARTED
from substrate.exceptions import BusLockedError, ProducerNotFoundError
from substrate.producer.producer import Producer
from substrate.record import locking
from substrate.record.projections.divergence import first_divergence
from substrate.record.projections.provenance import trace_ancestry, view_at
from substrate.record.record_reader import read_record
from substrate.record.replay import replay
from substrate.termination.policy import quiescence
from substrate.termination.recipes import threshold_count
from substrate.topology.topology import Initial, Topology
from substrate.trigger import PerEvent, Trigger
from substrate.view.standard import kind_count
from .performance import measure_append_rate
from .result import CheckResult, Status
from .run_checks import BASIC, COUNTER, CountReached


async def check_10_locking(root: Path) -> CheckResult:
    persist = root.parent / "c10-persist"
    fd = locking.acquire_lock(persist, start_time=time.time())
    try:
        await BASIC.run(persist, persistent=True)
    except BusLockedError:
        return CheckResult(
            10,
            "Persistent-bus locking",
            Status.PASS,
            "second runtime failed fast (BusLockedError)",
        )
    finally:
        locking.release_lock(fd)
    return CheckResult(
        10, "Persistent-bus locking", Status.FAIL, "second runtime did not fail fast"
    )


async def check_11_provenance(root: Path) -> CheckResult:
    async def doubler(inp: Any) -> AsyncIterator[CountReached]:
        yield CountReached(n=inp["n"] * 2)

    doubler_p: Producer[Any, CountReached] = Producer(doubler, (CountReached,))
    cascade: Trigger[CountReached, Any] = Trigger(
        on=CountReached,
        start=doubler_p,
        input=lambda c: {"n": c.event.n},
        policy=PerEvent(),
    )
    topo = Topology(
        producers=(COUNTER, doubler_p),
        triggers=(cascade,),
        initial=(Initial(COUNTER, None),),
        termination=quiescence(),
    )
    await topo.run(root)
    envs = list(read_record(root))
    started = [e for e in envs if e["kind"] == PRODUCER_STARTED]
    try:
        for st in started:
            inst = st["payload"]["producer"]["instance"]
            chain = trace_ancestry(root, inst)
            if chain[-1].cause != "RunStarted":
                return CheckResult(
                    11, "Provenance closure", Status.FAIL, f"{inst} does not trace to RunStarted"
                )
    except ProducerNotFoundError as exc:
        return CheckResult(11, "Provenance closure", Status.FAIL, f"dangling producer: {exc}")
    return CheckResult(
        11, "Provenance closure", Status.PASS, f"all {len(started)} producers trace to RunStarted"
    )


async def check_12_view_at(root: Path) -> CheckResult:
    await BASIC.run(root)
    envs = list(read_record(root))
    cr_seqs = [e["seq"] for e in envs if e["kind"] == "CountReached"]
    counts = kind_count(CountReached)
    at_2 = view_at(root, cr_seqs[1], counts)
    at_last = view_at(root, max(e["seq"] for e in envs), counts)
    if at_2 == 2 and at_last == 3:
        return CheckResult(
            12, "View-at fidelity", Status.PASS, "view_at folds match observed counts"
        )
    return CheckResult(
        12, "View-at fidelity", Status.FAIL, f"view_at(2)={at_2} view_at(last)={at_last}"
    )


async def check_13_divergence(root: Path) -> CheckResult:
    async def from_list(inp: Any) -> AsyncIterator[CountReached]:
        for n in inp["values"]:
            yield CountReached(n=n)

    def built(values: list[int]) -> Topology:
        c: Producer[Any, CountReached] = Producer(from_list, (CountReached,))
        return Topology(
            producers=(c,),
            initial=(Initial(c, {"values": values}),),
            termination=threshold_count(PRODUCER_COMPLETED, 1),
        )

    b_root = root.parent / "c13-b"
    await built([1, 2, 3]).run(root)
    await built([1, 2, 99]).run(b_root)
    div = first_divergence(root, b_root)
    if div is not None and div.hash_a != div.hash_b:
        return CheckResult(
            13,
            "Divergence localization",
            Status.PASS,
            f"localized at index {div.index} (seq {div.seq})",
        )
    return CheckResult(
        13, "Divergence localization", Status.FAIL, "perturbed decision not localized"
    )


async def check_14_diagnostic_invariance(root: Path) -> CheckResult:
    on_root = root.parent / "c14-on"
    await BASIC.run(root)
    await BASIC.run(on_root, diagnostics=True)
    if first_divergence(root, on_root) is None:
        return CheckResult(
            14, "Diagnostic invariance", Status.PASS, "bus D-8-identical with diagnostics on/off"
        )
    return CheckResult(14, "Diagnostic invariance", Status.FAIL, "diagnostics perturbed the bus")


async def check_15_perf(root: Path) -> CheckResult:
    rate, n = await measure_append_rate(root)
    floor = 40_000
    if rate >= floor:
        return CheckResult(
            15,
            "Performance floor (N-PERF-1)",
            Status.PASS,
            f"{rate:,.0f} appends/sec (n={n}, floor {floor:,})",
        )
    return CheckResult(
        15,
        "Performance floor (N-PERF-1)",
        Status.FAIL,
        f"{rate:,.0f} appends/sec < floor {floor:,} on this hardware (n={n}) — measured, not fudged",
    )


async def check_16_torn_tail(root: Path) -> CheckResult:
    await BASIC.run(root)
    hot = next(p for p in root.glob("events-*.jsonl"))
    data = hot.read_bytes()
    lines = data.splitlines(keepends=True)
    torn = b"".join(lines[:-1]) + lines[-1][:-5]
    hot.write_bytes(torn)
    recovered = list(read_record(root))
    r1 = replay(recovered, level="1")
    r2 = replay(recovered, level="2")
    recovered_exactly = r1.frame_count == len(recovered) and len(recovered) == len(lines) - 1
    levels_ok = r1.frame_count == len(recovered) and not r2.mismatches
    if recovered_exactly and levels_ok:
        return CheckResult(
            16,
            "Torn-tail recovery",
            Status.PASS,
            f"recovered to last complete frame ({len(recovered)}); replay Levels 1+2 succeed",
        )
    return CheckResult(
        16,
        "Torn-tail recovery",
        Status.FAIL,
        "did not recover to last complete frame / replay failed",
    )


async def check_17_input_build_failed(root: Path) -> CheckResult:
    async def producer_ok(_input: Any) -> AsyncIterator[CountReached]:
        yield CountReached(n=1)

    def _raise(c: Any) -> Any:
        raise ValueError("input builder boom")

    a_p: Producer[Any, CountReached] = Producer(producer_ok, (CountReached,), key="a")
    c_p: Producer[Any, CountReached] = Producer(producer_ok, (CountReached,), key="c")
    build_fails: Trigger[CountReached, Any] = Trigger(
        on=CountReached,
        start=c_p,
        input=_raise,
        policy=PerEvent(),
    )
    topo = Topology(
        producers=(a_p, c_p),
        triggers=(build_fails,),
        initial=(Initial(a_p, None),),
        termination=quiescence(),
    )
    await topo.run(root)
    envs = list(read_record(root))
    ibf = [
        e
        for e in envs
        if e["kind"] == INPUT_BUILD_FAILED and e["payload"].get("trigger_id") == build_fails.id
    ]
    started_c = [
        e
        for e in envs
        if e["kind"] == PRODUCER_STARTED and e["payload"]["producer"]["kind"] == c_p.kind
    ]
    if ibf and not started_c:
        return CheckResult(
            17,
            "InputBuildFailed visibility",
            Status.PASS,
            "input_builder raise -> sequenced event; no Producer started",
        )
    return CheckResult(
        17,
        "InputBuildFailed visibility",
        Status.FAIL,
        "InputBuildFailed not recorded or Producer started",
    )
