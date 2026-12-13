# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey

from __future__ import annotations

import time
from collections.abc import AsyncIterator
from pathlib import Path
from typing import Any

from ..kernel.kinds import INPUT_BUILD_FAILED, PRODUCER_COMPLETED, PRODUCER_STARTED
from ..kernel.producer import Producer
from ..kernel.topology import Initial, Topology
from ..kernel.trigger import Trigger
from ..kernel.errors import BusLockedError, ProducerNotFound
from ..kernel.termination import quiescence
from ..termination import threshold_count
from ..kernel.runtime import Runtime
from ..kernel.trigger import PerEvent
from ..views import KindCount
from ..record_views.provenance import trace_ancestry, view_at
from ..record_views.divergence import first_divergence
from ..replay import replay
from ..kernel.log.record_reader import read_record
from .result import CheckResult, Status
from .run_checks import BASIC, COUNTER, CountReached


async def check_10_locking(root: Path) -> CheckResult:
    from ..kernel.log import locking

    persist = root.parent / "c10-persist"
    fd = locking.acquire_lock(persist, start_time=time.time())
    try:
        Runtime(persist, persistent=True)  # construction is fine; run() acquires
        try:
            await Runtime(persist, persistent=True).run(BASIC)
            return CheckResult(
                10, "Persistent-bus locking", Status.FAIL, "second runtime did not fail fast"
            )
        except BusLockedError:
            return CheckResult(
                10,
                "Persistent-bus locking",
                Status.PASS,
                "second runtime failed fast (BusLockedError)",
            )
    finally:
        locking.release_lock(fd)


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
    await Runtime(root).run(topo)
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
    except ProducerNotFound as exc:
        return CheckResult(11, "Provenance closure", Status.FAIL, f"dangling producer: {exc}")
    return CheckResult(
        11, "Provenance closure", Status.PASS, f"all {len(started)} producers trace to RunStarted"
    )


async def check_12_view_at(root: Path) -> CheckResult:
    await Runtime(root).run(BASIC)
    envs = list(read_record(root))
    cr_seqs = [e["seq"] for e in envs if e["kind"] == "CountReached"]
    at_2 = view_at(root, cr_seqs[1], KindCount("CountReached"))
    at_last = view_at(root, max(e["seq"] for e in envs), KindCount("CountReached"))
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

    # one counter whose values come from its input; two runs differ at the third value, so
    # first_divergence localizes the perturbed decision. The Producer kind derives from the body.
    def built(values: list[int]) -> Topology:
        c: Producer[Any, CountReached] = Producer(from_list, (CountReached,))
        return Topology(
            producers=(c,),
            initial=(Initial(c, {"values": values}),),
            termination=threshold_count(PRODUCER_COMPLETED, 1),
        )

    b_root = root.parent / "c13-b"
    await Runtime(root).run(built([1, 2, 3]))
    await Runtime(b_root).run(built([1, 2, 99]))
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
    await Runtime(root).run(BASIC)
    await Runtime(on_root, diagnostics=True).run(BASIC)
    if first_divergence(root, on_root) is None:
        return CheckResult(
            14, "Diagnostic invariance", Status.PASS, "bus D-8-identical with diagnostics on/off"
        )
    return CheckResult(14, "Diagnostic invariance", Status.FAIL, "diagnostics perturbed the bus")


async def check_15_perf(root: Path) -> CheckResult:
    # A LIGHTWEIGHT floor probe (the full pytest-benchmark gate + regression-vs-previous-tag
    # is the dedicated benchmark, test_performance.py). Here: measure append throughput at the
    # F-PRED-1 filtered reference shape and report the REAL number. v1.0 first release has no
    # previous tag, so the regression clause is N/A; the floor is the gate. Honest: if the
    # floor is not met on THIS hardware, FAIL with the measured rate (do not fudge).
    # Floor = 40,000 appends/sec per product amendment A2.1 (the original 100K was derived from
    # a prototype that did not measure the required RFC-8785 canonical encoding; recalibrated
    # to a ~28% margin under the measured ~56K). The dominant per-append cost is the
    # pure-Python rfc8785 encoder (D-7-required, unchanged); a compiled JCS encoder is the
    # post-1.0 lever if a deterministic firehose ever needs more.
    from .performance import measure_append_rate

    rate, n = await measure_append_rate(root)
    floor = 40_000  # product amendment A2.1 (was 100K)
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
    await Runtime(root).run(BASIC)
    hot = next(p for p in root.glob("events-*.jsonl"))
    data = hot.read_bytes()
    # truncate mid-final-frame (simulate a crash): keep all but the last 5 bytes of the tail
    lines = data.splitlines(keepends=True)
    torn = b"".join(lines[:-1]) + lines[-1][:-5]
    hot.write_bytes(torn)
    recovered = list(read_record(root))
    # §7 check 16: recover to EXACTLY the last complete frame, AND replay Levels 1 AND 2
    # SUCCEED on the recovered record. Assert both levels (not just Level 1).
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

    # two Producers share the `producer_ok` body, so each pins a `key` for a distinct kind. The
    # Trigger's input builder raises, so a sequenced InputBuildFailed lands and the target
    # Producer (`producer-ok-c`) never starts.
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
    await Runtime(root).run(topo)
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
