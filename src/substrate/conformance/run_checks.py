# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey

from __future__ import annotations

import time
from collections.abc import AsyncIterator
from pathlib import Path
from typing import Any

from msgspec import Struct

# Direct concrete-module imports (NOT via substrate.api): conformance is an internal module,
# and importing api here would form a cycle (api re-exports run_conformance for the CLI).
from ..kernel.kinds import (
    PREDICATE_QUARANTINED,
    PRODUCER_COMPLETED,
    PRODUCER_EMITTED_INVALID,
    PRODUCER_FAILED,
    RUN_FINALISED,
    TERMINATION_MATCHED,
    TRIGGER_FIRED,
    InvalidReason,
    RunStatus,
)

# The check topologies are frozen `declaration.Topology` values built from typed parts (refactor
# stage 5): a Producer derives its kind from its body, a Trigger its id as `<start>-on-<event>`,
# so no author string names a part. `declaration.py` is untouched by this conversion.
from ..kernel.producer import Producer
from ..kernel.topology import Initial, Topology
from ..kernel.trigger import Trigger
from ..composition import Embedded, EmbeddedInput
from ..kernel.termination import Decision, TerminationPolicy, quiescence
from ..termination import threshold_count
from ..kernel.external_event import append_at_rest
from ..kernel.runtime import Runtime
from ..kernel.trigger import Once, PerEvent
from ..kernel.lifecycle import ProducerFailed
from ..record_views.divergence import first_divergence
from ..replay import replay
from ..kernel.log.record_reader import read_record
from .result import CheckResult, Status


# ── shared fixtures ────────────────────────────────────────────────────────────
class CountReached(Struct, frozen=True):
    n: int


class FailReason(Struct, frozen=True):
    reason: str


async def _counter(_input: Any) -> AsyncIterator[CountReached]:
    for n in range(1, 4):
        yield CountReached(n=n)


# The canonical smallest topology as a frozen declaration: one `counter` Producer (kind derived
# from the `_counter` body), no triggers, finalised the moment the counter completes. Checks 3,
# 5, 6, 9, 10, 12, 14 and 16 run it; check 7 embeds it as its inner substrate. A declaration
# carries no run state, so the one value runs many times.
COUNTER: Producer[Any, CountReached] = Producer(_counter, (CountReached,))
BASIC = Topology(
    producers=(COUNTER,),
    initial=(Initial(COUNTER, None),),
    termination=threshold_count(PRODUCER_COMPLETED, 1),
)


# ── the checks (each returns a CheckResult) ─────────────────────────────────────
async def check_1_retry_enrichment(root: Path) -> CheckResult:
    # A Trigger fired by ProducerFailed sees the failure reason staged from the same event.
    async def failing(_input: Any) -> AsyncIterator[CountReached]:
        raise RuntimeError("boom")
        yield  # pragma: no cover

    async def retrier(inp: Any) -> AsyncIterator[CountReached]:
        yield CountReached(n=len(str(inp.get("reason", "") if hasattr(inp, "get") else "")))

    failing_p: Producer[Any, CountReached] = Producer(failing, (CountReached,))
    retry_p: Producer[Any, CountReached] = Producer(retrier, (CountReached,))
    # on ProducerFailed, start the retrier with the failure reason read off the SAME event's typed
    # payload. The id derives as `retrier-on-producer-failed`. ProducerFailed is the lifecycle
    # Struct, so the subscription matches the kernel kind `substrate.ProducerFailed`.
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
        # ProducerFailed is a kernel lifecycle event no declared Producer emits; declare it
        # external so the Trigger may subscribe to it.
        external=(ProducerFailed,),
    )
    await Runtime(root).run(topo)
    envs = list(read_record(root))
    failed = [e for e in envs if e["kind"] == PRODUCER_FAILED]
    fired = [
        e
        for e in envs
        if e["kind"] == TRIGGER_FIRED and e["payload"].get("trigger_id") == on_fail.id
    ]
    # §7 check 1: the retry Trigger must see the failure reason STAGED FROM THE SAME EVENT —
    # not merely fire. The input_builder reads event.payload["error"]; assert that the failed
    # producer's error reached the retry's RECORDED resolved input (the enrichment is on the
    # log, citable), not just that a firing happened.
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
    # Cascade order is total + recorded; resolved inputs recorded in TriggerFired.
    async def doubler(inp: Any) -> AsyncIterator[CountReached]:
        yield CountReached(n=inp["n"] * 2)

    doubler_p: Producer[Any, CountReached] = Producer(doubler, (CountReached,))
    # the one legal cascade: the counter's first CountReached fires the doubler exactly once.
    double: Trigger[CountReached, Any] = Trigger(
        on=CountReached,
        start=doubler_p,
        when=lambda c: c.event.n == 1,
        input=lambda c: {"n": c.event.n},
        policy=Once(),
    )
    topo = Topology(
        producers=(COUNTER, doubler_p),
        triggers=(double,),
        initial=(Initial(COUNTER, None),),
        termination=quiescence(),
    )
    await Runtime(root).run(topo)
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
    # N+1 appends through a bound-1 admission queue all complete; log intact.
    await Runtime(root, admission=1).run(BASIC)
    counted = [e for e in read_record(root) if e["kind"] == "CountReached"]
    if [e["payload"]["n"] for e in counted] == [1, 2, 3]:
        return CheckResult(3, "Backpressure liveness", Status.PASS, "all emissions through bound-1")
    return CheckResult(3, "Backpressure liveness", Status.FAIL, "emissions lost under bound-1")


async def check_4_invalid_emission(root: Path) -> CheckResult:
    class Undeclared(Struct, frozen=True):
        x: int

    async def bad(_input: Any) -> AsyncIterator[Undeclared]:
        yield Undeclared(x=1)

    # the Producer declares CountReached but the body yields the undeclared Undeclared — the
    # schema-boundary rejection is the property under test. Producer[Any, Any] because the
    # declared `emits` and the body's yield deliberately differ.
    bad_p: Producer[Any, Any] = Producer(bad, (CountReached,))
    topo = Topology(
        producers=(bad_p,),
        initial=(Initial(bad_p, None),),
        termination=quiescence(),
    )
    await Runtime(root).run(topo)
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
    # A logical-cooldown run finalises via quiescence.
    result = await Runtime(root).run(BASIC)
    envs = list(read_record(root))
    if result.status == RunStatus.FINALISED and envs[-1]["kind"] == RUN_FINALISED:
        return CheckResult(
            5, "Quiescence", Status.PASS, "logical-cooldown run finalised on quiescence"
        )
    return CheckResult(5, "Quiescence", Status.FAIL, f"status={result.status}")


async def check_6_replay_roundtrip(root: Path) -> CheckResult:
    # The deferral is SCOPED to the Level-3(b) byte-identity clause ONLY (spec amendment
    # A1.1 — needs a t-replay writer). Level 2 SHIPS and MUST pass: it reproduces every
    # decision + resolved input. So a genuine Level-2 mismatch here is a FAIL (review #5
    # FIX A) — NOT masked as DEFERRED; only the 3(b) clause is deferred.
    await Runtime(root).run(BASIC)
    r2 = replay(root, level="2")
    if r2.mismatches:
        return CheckResult(
            6,
            "Replay round-trip",
            Status.FAIL,
            f"Level 2 (which SHIPS, not deferred) had {len(r2.mismatches)} mismatch(es): "
            f"first at seq {r2.mismatches[0].seq}",
        )
    append_at_rest(root, CountReached(n=0))  # a second run on the same record (master ruling 6)
    r2_runs = replay(root, level="2")
    if r2_runs.mismatches or r2_runs.decisions_verified != r2.decisions_verified:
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
        # 3b returning instead of raising would mean it shipped — that is NOT the deferred
        # state and would be a real surprise; flag it rather than silently calling it deferred.
        return CheckResult(
            6, "Replay round-trip", Status.FAIL, "Level 3(b) unexpectedly did not defer"
        )
    except NotImplementedError:
        pass
    # Level 2 PASSED; only the 3(b) byte-identity clause is deferred (A1.1).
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
    # the inner substrate is the canonical `BASIC` counter topology (a Topology is callable as a
    # builder, so embedded_substrate runs it unchanged); its CountReached kinds map to OuterTick,
    # and nothing else crosses the boundary. The export map is a field of the Embedded declaration
    # (keyed by the inner Struct class); the embedded Producer's kind derives from its `start`.
    embedded_p: Embedded[Any, Any] = Embedded.of(
        BASIC, (OuterTick,), exports={CountReached: OuterTick}
    )
    outer = Topology(
        producers=(embedded_p,),
        initial=(Initial(embedded_p, EmbeddedInput(inner_root=str(inner_root))),),
        termination=quiescence(),
    )
    await Runtime(root).run(outer)
    outer_kinds = [e["kind"] for e in read_record(root)]
    crossed = [e for e in read_record(root) if e["kind"] == "OuterTick"]
    if crossed and "CountReached" not in outer_kinds:
        return CheckResult(
            7, "Export boundary", Status.PASS, "only mapped kinds crossed; inner kinds did not"
        )
    return CheckResult(7, "Export boundary", Status.FAIL, "boundary leaked or dropped mapped kinds")


async def check_8_quarantine(root: Path) -> CheckResult:
    def slow_pred(context: Any) -> bool:
        time.sleep(0.0005)  # ~500us, over the 100us budget
        return False

    # two Producers share the `_counter` body, so the second pins a `key` to derive a distinct
    # kind (`counter-noop`). §7 check 8 requires "a TerminationPolicy that ESCALATES on it" —
    # finalise the run the moment a PredicateQuarantined lands (escalation driven by the
    # quarantine, not by quiescence), proving the quarantine is matchable by a policy, not just
    # visible.
    noop_p: Producer[Any, CountReached] = Producer(_counter, (CountReached,), key="noop")
    slow: Trigger[CountReached, Any] = Trigger(
        on=CountReached,
        start=noop_p,
        when=slow_pred,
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
    await Runtime(root).run(topo)
    envs = list(read_record(root))
    q = [e for e in envs if e["kind"] == PREDICATE_QUARANTINED]
    tm = [e for e in envs if e["kind"] == TERMINATION_MATCHED]
    quarantined_ok = bool(q) and q[0]["payload"]["reason"] == "budget" and q[0]["payload"]["k"] == 3
    # the escalation: a TerminationMatched (the escalate-on-quarantine policy) appears AFTER
    # the quarantine, and the run finalised because of it.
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
    # Same record replayed twice at Level 1/2 is byte-identical (N-DET-1) — and two runs of the
    # same deterministic topology are D-8-equivalent.
    await Runtime(root).run(BASIC)
    r_a = replay(root, level="1")
    r_b = replay(root, level="1")
    second = root.parent / "c9-b"
    await Runtime(second).run(BASIC)
    if r_a.counts == r_b.counts and first_divergence(root, second) is None:
        return CheckResult(9, "Determinism", Status.PASS, "replay stable; two runs D-8-equivalent")
    return CheckResult(9, "Determinism", Status.FAIL, "replay or D-8 equivalence broken")
