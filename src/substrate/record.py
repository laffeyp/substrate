# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""`Record` — the typed read model, with inspection queries as methods (r4:927).

A `Record` is the single read handle a caller holds for an open or closed run. Every
inspection function here accepts a `Record`, a record root path, OR an iterable of
envelope dicts, and each is bound to `Record` as a method at the bottom of this module
so `record.topology_graph()`, `record.narrate()`, `record.explain_producer(...)` all
work; the module-level functions keep working for callers that already pass a `Record`
or a path as the first argument.

The module merges three concerns that were separate modules until stage 12:

  - **graph projections** (was `record_graph.py`): `topology_graph(record)` reads the
    static Producer-kind structure from the RunStarted manifest; `run_graph(record)`
    reconstructs the dynamic run-as-graph — every Producer instance as a node, its
    spawn link, its lifecycle span, and the events it emitted.

  - **inspection + divergence** (was `record_inspect.py`): `explain_producer`,
    `trace_ancestry`, `view_at`, `decisions_between`, `first_divergence`,
    `all_divergences` — the provenance-closure and D-8 comparator surface.

  - **narration** (was `record_narrate.py`): `narrate` and `narration_summary`
    render a run's causal beats as prose. Suppresses lifecycle bracketing by default
    (`lifecycle=True` recovers every frame).

The writer stays in `substrate.kernel.log` (r4:927 "writer stays in kernel as
kernel/log/"). All functions are pure, deterministic, read-only (F-OBS-6): no bus
emission, no record mutation. The vocabulary discipline holds in the output — typed
fields, sequence numbers, the nine-piece vocabulary, no prose in the structured
outputs.
"""

from __future__ import annotations

import json
import re
from collections.abc import Callable, Iterable, Iterator
from enum import StrEnum
from pathlib import Path
from typing import Any

from msgspec import Struct

from .kernel.constants import INITIAL_TRIGGER_ID
from .kernel.kinds import (
    INJECTION_APPLIED,
    INPUT_BUILD_FAILED,
    PREDICATE_QUARANTINED,
    PRODUCER_CANCELLED,
    PRODUCER_COMPLETED,
    PRODUCER_EMITTED_INVALID,
    PRODUCER_FAILED,
    PRODUCER_STARTED,
    RUN_FINALISED,
    RUN_STARTED,
    TERMINATION_MATCHED,
    TRIGGER_FIRED,
    RunFailureReason,
    RunStatus,
)
from .kernel.encoding import content_hash
from .kernel.errors import ProducerNotFound, SequenceOutOfRange
from .kernel.lifecycle import (
    InjectionApplied,
    InputBuildFailed,
    PredicateQuarantined,
    ProducerCancelled,
    ProducerCompleted,
    ProducerEmittedInvalidEvent,
    ProducerFailed,
    ProducerStarted,
    RunFinalised,
    RunStarted,
    TerminationMatched,
    TriggerFired,
)
from .kernel.envelope import Event, ProducerRef
from .kernel.log.live import attach as attach  # re-export for substrate.record.attach
from .kernel.log.read_model import Explanation, Record
from .kernel.log.record_reader import load_envelopes
from .kernel.protocols import View
from .kernel.termination import Decision


# ─────────────────────────────────────────────────────────────────────────────
# Graph projections (was record_graph.py). Two pure projections — the STATIC
# topology_graph(record) read from the RunStarted manifest, and the DYNAMIC
# run_graph(record) reconstructed from lifecycle + provenance events.
# ─────────────────────────────────────────────────────────────────────────────


class ProducerStatus(StrEnum):
    """A Producer instance's status in `run_graph` (a five-value string set)."""

    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    RUNNING = "running"
    INTERRUPTED = "interrupted"


_END_KINDS = {
    PRODUCER_COMPLETED: ProducerStatus.COMPLETED,
    PRODUCER_FAILED: ProducerStatus.FAILED,
    PRODUCER_CANCELLED: ProducerStatus.CANCELLED,
}
_RUN_FAILURE_REASONS = frozenset(RunFailureReason)


# ── static structure (topology_graph) ───────────────────────────────────────────────────────
class ProducerNode(Struct, frozen=True):
    """A Producer KIND in the topology. `emits` are the event kinds it may emit (its declared
    schemas); `is_initial` is True when the run starts this kind at open (an entry point).

    `is_initial` is NOT "no Trigger starts it": in a cyclic topology (e.g. a round-robin where
    `after-N` wraps to start speaker-1), an entry Producer is also a Trigger's target, so the
    only reliable signal is the manifest's `initial_producers` (the topology's initial Producer
    kinds, vocabulary v0.7), not the Trigger graph."""

    kind: str
    emits: tuple[str, ...]
    deterministic: bool
    is_initial: bool


class TriggerEdge(Struct, frozen=True):
    """A Trigger: when an event matching `on` (its subscription) lands and its predicate holds,
    start the `starts` Producer. `policy` is the firing policy (Once / PerEvent / PerKey /
    WhileTrue). The predicate itself is code, not recorded — only its effect (a firing) is."""

    id: str
    policy: str
    on: tuple[str, ...]
    starts: str


class RouteEdge(Struct, frozen=True):
    """A Route: stages data forward into `slot` for a later Trigger's input. The manifest records
    the route's id and target slot (the citable identity); the source subscription and transform
    are code, surfaced at runtime as the InjectionApplied events in the run-as-graph."""

    id: str
    slot: str


class TopologyGraph(Struct, frozen=True):
    """The static structure of a run's topology, read from its RunStarted manifest: Producer-kind
    nodes, Trigger spawn-edges, Route staging-edges, the View names, and the TerminationPolicy
    descriptor(s)."""

    producers: tuple[ProducerNode, ...]
    triggers: tuple[TriggerEdge, ...]
    routes: tuple[RouteEdge, ...]
    views: tuple[str, ...]
    termination: tuple[str, ...]


def topology_graph(record: Record | Path | str | Iterable[dict[str, Any]]) -> TopologyGraph:
    """The STATIC topology structure, from the RunStarted manifest (the only place a run records
    its topology). Producer kinds are nodes (with what they emit and whether the run starts them at
    open — `is_initial`, from the manifest's `initial_producers`); Triggers and Routes are the
    edges. Reads `Record.topology()`, so a path, an opened `Record` or an envelope iterable all
    work. Raises `RecordIncompleteError` if the record has no RunStarted manifest (an empty or
    truncated record has no topology to project)."""
    manifest = Record.of(record).topology()
    initial = frozenset(manifest.initial_kinds())
    return TopologyGraph(
        producers=tuple(
            ProducerNode(
                kind=pk.kind,
                emits=tuple(sorted(pk.schemas)),
                deterministic=pk.deterministic,
                is_initial=pk.kind in initial,
            )
            for pk in manifest.producer_kinds
        ),
        triggers=tuple(
            TriggerEdge(id=t.id, policy=t.firing_policy, on=tuple(t.subscription), starts=t.starts)
            for t in manifest.triggers
        ),
        routes=tuple(RouteEdge(id=r.id, slot=r.slot) for r in manifest.routes),
        views=tuple(manifest.views),
        termination=tuple(manifest.policies),
    )


# ── dynamic run-as-graph (run_graph) ─────────────────────────────────────────────────────────
class ProducerInstance(Struct, frozen=True):
    """One Producer INSTANCE in a run: its kind, its spawn link (`parent` instance + the
    `trigger_id` that started it — `__initial__` for an initial Producer), its lifecycle SPAN
    (`fired_seq` when its Trigger SCHEDULED it; `started_seq` .. `ended_seq` when it actually ran,
    `ended_seq` None while still running) and end `status` (completed / failed / cancelled /
    running / interrupted), the resolved-input hash it ran on, and the application event kinds it
    `emitted` (in seq order). **"interrupted"** = started, no end-record, AND the run is over
    (terminal or paused) — it will never complete (e.g. a Producer cut off by a pause); "running"
    is reserved for an un-ended instance in a still-INCOMPLETE run (genuinely live).

    RENDERING CONCURRENCY — read this before drawing a run-as-graph. The seq-span faithfully
    encodes bus-timeline concurrency (a Producer is running at seq N iff started_seq <= N <
    ended_seq), BUT in fast or deterministic runs the single writer serializes near-instant
    Producers, so the spans can look SEQUENTIAL even for genuinely concurrent Producers (in the
    CI demo fixtures, the fast reviewers have disjoint spans). Derive "ran concurrently" from the
    SPAWN STRUCTURE — Producers spawned by one firing / at adjacent seqs (e.g. all sharing a
    trigger_id and spawning at adjacent `fired_seq`) are concurrent siblings — NOT from
    span-overlap alone, or a fast run will flatten the parallelism the UI must show. Anchor each
    lifespan at `fired_seq` (when it was scheduled), the t-free firing anchor the design uses."""

    kind: str
    instance: str
    parent: str | None
    trigger_id: str | None
    firing_key: str | None
    input_sha256: str | None
    fired_seq: int | None
    started_seq: int | None
    ended_seq: int | None
    status: ProducerStatus
    emitted: tuple[str, ...]


class RunGraph(Struct, frozen=True):
    """The dynamic run-as-graph: every Producer instance (the spawn forest, in spawn-seq order)
    with its span and emitted events, plus the run-level outcome the handoff's outcome surface
    needs. `status` is "incomplete" | "paused" | "finalised" | "failed" (the last three match
    RunResult.status). **"failed"** is a RUN-level failure with a terminal RunFinalised (the run
    died: view_failure / kernel_error / stuck_quiescent) — distinct from a clean "finalised" run
    that had Producer-level failures inside it (that finished-!=-worked case is the per-instance
    statuses, not the run status). **"incomplete"** is no terminal RunFinalised: either still
    being written (if live-followed) OR torn/medium-failed (the fsync-gate path fails WITHOUT a
    terminal — absence-of-terminal encodes medium failure); a static "incomplete" read is NOT a
    clean "running", so a torn record never reads as fine (§7.2). "paused" awaits external input.
    `final_reason` is the RunFinalised reason (None for an ordinary finalise; the failure reason
    for a "failed" run). `paused_on` is the resume_condition when status is PAUSED."""

    instances: tuple[ProducerInstance, ...]
    status: RunStatus
    final_reason: str | None
    paused_on: str | None


def run_graph(record: Record | Path | str | Iterable[dict[str, Any]]) -> RunGraph:
    """The DYNAMIC run-as-graph: every Producer instance with its spawn link, lifecycle span,
    status, and emitted events — the concurrent, causal shape of how the run grew. Built from the
    TriggerFired / ProducerStarted-Completed-Failed-Cancelled lifecycle events (the same instance/
    parent links the inspect provenance surface uses). Instances are returned in spawn order
    (by started_seq). Reads the typed events of a `Record` (a path, an opened `Record`, or an
    envelope iterable all work); a lifecycle frame missing a required field raises."""
    fired: dict[str, tuple[TriggerFired, int]] = {}  # instance -> (its TriggerFired, seq)
    started: dict[str, tuple[ProducerRef, int]] = {}  # instance -> (its ref, seq)
    ended: dict[str, tuple[ProducerStatus, int]] = {}  # instance -> (status, end seq)
    emitted: dict[str, list[str]] = {}  # instance -> app event kinds, seq order
    finalised = False
    final_reason: str | None = None
    paused = False
    paused_at: int | None = None
    paused_resume_condition: str | None = None
    last_seq = -1

    for event in Record.of(record).events():
        kind = event.kind
        payload = event.payload
        seq = event.seq
        last_seq = max(last_seq, seq)
        if kind == TRIGGER_FIRED:
            fired[payload.instance] = (payload, seq)
        elif kind == PRODUCER_STARTED:
            started[payload.producer.instance] = (payload.producer, seq)
        elif kind in _END_KINDS:
            ended[payload.producer.instance] = (_END_KINDS[kind], seq)
        elif kind == RUN_FINALISED:
            finalised = True
            final_reason = str(payload.reason) if payload.reason else None
        elif kind == TERMINATION_MATCHED and payload.decision == Decision.PAUSE_AWAIT_INPUT.value:
            paused_at = seq
            rc = payload.resume_condition
            paused_resume_condition = str(rc) if rc else None
        elif not kind.startswith("substrate.") and event.producer is not None:
            emitted.setdefault(event.producer.instance, []).append(kind)

    # A pause is the run's state only while nothing follows it: a session pauses at the end of
    # every turn and resumes on the next, so a pause that a resume followed is history (lens
    # audit F029: a live session mid-turn read as PAUSED, its running Producers "interrupted").
    paused = paused_at is not None and paused_at == last_seq
    instances: list[ProducerInstance] = []
    for inst in set(fired) | set(started):  # the union: a firing and/or a start witnesses it
        f = fired.get(inst)
        fire, fired_seq = f if f else (None, None)
        s = started.get(inst)
        ref, start_seq = s if s else (None, None)
        end = ended.get(inst)
        if end is not None:
            status, end_seq = end
        else:
            # no end-record: "running" only while the run is still INCOMPLETE (genuinely un-ended);
            # in a terminal/paused run it will NEVER end -> "interrupted" (e.g. a Producer cut off by
            # a pause: started, never completed, run over). A finished run must not show live work. #38
            status, end_seq = (
                (ProducerStatus.INTERRUPTED if (finalised or paused) else ProducerStatus.RUNNING),
                None,
            )
        instances.append(
            ProducerInstance(
                kind=str(
                    (fire.factory if fire else None) or (ref.kind if ref else None) or "<unknown>"
                ),
                instance=inst,
                parent=ref.parent if ref else None,
                trigger_id=fire.trigger_id if fire else None,
                firing_key=fire.firing_key if fire else None,
                input_sha256=fire.input_sha256 if fire else None,
                fired_seq=fired_seq,
                started_seq=start_seq if s else fired_seq,
                ended_seq=end_seq,
                status=status,
                emitted=tuple(emitted.get(inst, [])),
            )
        )
    # spawn order: by started_seq (None sorts last), then instance for stability.
    instances.sort(
        key=lambda p: (p.started_seq if p.started_seq is not None else 1 << 62, p.instance)
    )
    # run-level outcome, matching RunResult.status: a run-level FAILURE finalise (view_failure /
    # kernel_error / stuck_quiescent) is "failed" — NOT "finalised" — so the outcome surface can't
    # render a kernel-errored run as a clean green finalise (§7.2). A clean finalise that had
    # Producer-level failures INSIDE it is still "finalised"; that finished-!=-worked case is the
    # per-instance statuses + the failure tally, not the run-level status. (review #30 finding 1.)
    if finalised:
        run_status = (
            RunStatus.FAILED if final_reason in _RUN_FAILURE_REASONS else RunStatus.FINALISED
        )
    elif paused:
        run_status = RunStatus.PAUSED
    else:
        # no terminal RunFinalised: the record is INCOMPLETE — either still being written (if it
        # is being live-followed) OR torn/medium-failed (the fsync-gate path fails the run WITHOUT
        # a RunFinalised — absence-of-terminal IS the encoding of medium failure). Events alone
        # cannot distinguish the two; that is out-of-band (the follow/liveness context). The §7.2-
        # safe default for a STATIC read is "incomplete" (indeterminate / not a clean "running"),
        # so a torn record never reads as fine. (review #31.)
        run_status = RunStatus.INCOMPLETE
    return RunGraph(
        instances=tuple(instances),
        status=run_status,
        final_reason=final_reason,
        paused_on=paused_resume_condition if run_status == RunStatus.PAUSED else None,
    )


# ─────────────────────────────────────────────────────────────────────────────
# Inspection + divergence (was record_inspect.py). Provenance closure, View values
# at a seq, decision sequences, and the two D-8 comparators (first_divergence +
# all_divergences). All deterministic, read-only, return typed structures that
# cite sequence numbers.
# ─────────────────────────────────────────────────────────────────────────────


class Divergence(Struct, frozen=True):
    """The first point two records of the same topology diverge (technical §14 / D-8).

    `index` is the position in the seq-ordered comparison sequence; `seq` is the bus
    seq of the diverging frame in record A (or the shorter record's end). `kind_a` /
    `kind_b` and `hash_a` / `hash_b` are the (kind, canonical payload hash) pair that
    differs. When one record is a strict prefix of the other, the longer record's extra
    frame is the divergence and the shorter side's fields are None.
    """

    index: int
    seq: int
    kind_a: str | None
    kind_b: str | None
    hash_a: str | None
    hash_b: str | None


class FrameDiff(Struct, frozen=True):
    """One field-level difference the all-frames comparator (`all_divergences`) found at a frame
    position. `index` is the position in the seq-ordered comparison; `seq` is the bus seq of the
    frame in record A (the shorter record's end for a length mismatch). `field` names what differs:
    "kind" when the frame kinds differ, a payload key when a payload field differs, "payload" for a
    non-dict payload, or "<frame-only-in-a>" / "<frame-only-in-b>" for a frame one record has and
    the other does not. `kind_a` is record A's frame kind AFTER the name map is applied; `kind_b` is
    record B's. `value_a` / `value_b` are the two differing values (record A's already name-mapped
    and identity-normalized); a value absent on one side is None.
    """

    index: int
    seq: int
    kind_a: str | None
    kind_b: str | None
    field: str
    value_a: Any
    value_b: Any


def explain_producer(
    record: Record | Path | str | Iterable[dict[str, Any]], producer: str
) -> Explanation:
    """The typed cause of `producer`'s existence: the TriggerFired that scheduled it
    (or the run open, for an initial Producer), with its resolved-input hash. O(record)
    once. Raises ProducerNotFound if the instance has no firing on the record."""
    return Record.of(record).explain(producer)


def trace_ancestry(
    record: Record | Path | str | Iterable[dict[str, Any]], producer: str
) -> tuple[Explanation, ...]:
    """The spawn chain from `producer` up to the root, root-LAST: index 0 is `producer`
    itself, each subsequent entry its parent, ending at the initial Producer (cause
    RunStarted). Acyclic by construction; a missing link raises ProducerNotFound. The
    chain is the provenance-closure witness (conformance check 11)."""
    rec = Record.of(record)
    chain: list[Explanation] = []
    seen: set[str] = set()
    current: str | None = producer
    while current is not None:
        exp = rec.explain(current)
        if exp.instance in seen:  # defensive: the spawn relation is acyclic, but never loop
            raise ProducerNotFound(f"cycle detected in ancestry at instance={exp.instance!r}")
        seen.add(exp.instance)
        chain.append(exp)
        current = exp.parent
    return tuple(chain)


def view_at(record: Record | Path | str | Iterable[dict[str, Any]], seq: int, view: View) -> Any:
    """Reconstruct a View's state as observed at sequence `seq` (Level-1 replay truncated
    at seq): fold every matching event with seq <= `seq` into the provided View instance
    and return its value() (technical §14, conformance check 12 — view-at fidelity).

    Takes a View INSTANCE, not a name: a record stores event payloads, not View code, so
    the caller supplies the View whose update()/subscription define the fold. (Spec §16
    signature is `view_at(record, seq, view: str)` assuming the topology's View code is
    available by name; the instance form is the honest dependency — flagged as a spec
    flow-back in BLACKBOARD.) The View should be fresh; folding is not idempotent.

    Blob Claim Checks are redeemed before folding (Sprint 095), so view_at at a seq equals the
    live View value at that seq. An already-loaded envelope iterable is folded as given."""
    rec = Record.of(record)
    max_seq = max((int(e["seq"]) for e in rec.events_raw() if "seq" in e), default=-1)
    if seq < 0 or seq > max_seq:
        raise SequenceOutOfRange(
            f"seq {seq} is outside the record [0, {max_seq}] (view_at fidelity, §14)"
        )
    sub = view.subscription
    for event in rec.events():
        if event.seq > seq:
            break  # events are yielded in dense seq order; nothing further qualifies
        if sub.matches(event):
            view.update(event)
    return view.value()


def decisions_between(
    record: Record | Path | str | Iterable[dict[str, Any]], a: int, b: int
) -> tuple[Any, ...]:
    """Every runtime decision (substrate.* frame) with a <= seq <= b, in seq order, as
    reconstructed Event objects (technical §14). The kernel's decision record over a
    sequence window — Level-2 reads, no re-execution."""
    if a > b:
        raise SequenceOutOfRange(f"decisions_between: a={a} > b={b}")
    out: list[Any] = []
    for env in Record.of(record).events_raw():  # as written: a decision's payload stays its dict
        s = int(env.get("seq", -1))
        if a <= s <= b and str(env.get("kind", "")).startswith("substrate."):
            out.append(Event.from_envelope(env))
    return tuple(out)


def first_divergence(rec_a: Any, rec_b: Any) -> Divergence | None:
    """The first index where two records' D-8 comparison sequences differ, or None if
    they are equivalent (technical §14, conformance check 13). The comparison sequence is
    (kind, canonical payload hash) per frame in seq order; supplementary metadata (t,
    host, config) is excluded by construction (it is never hashed here)."""
    env_a = load_envelopes(rec_a)
    env_b = load_envelopes(rec_b)
    seq_a = [(str(e.get("kind")), _payload_hash(e)) for e in env_a]
    seq_b = [(str(e.get("kind")), _payload_hash(e)) for e in env_b]
    # (seq_a / seq_b are the D-8 comparison sequences: (kind, decision-identity hash).)
    n = min(len(seq_a), len(seq_b))
    for i in range(n):
        if seq_a[i] != seq_b[i]:
            return Divergence(
                index=i,
                seq=int(env_a[i].get("seq", i)),
                kind_a=seq_a[i][0],
                kind_b=seq_b[i][0],
                hash_a=seq_a[i][1],
                hash_b=seq_b[i][1],
            )
    if len(seq_a) == len(seq_b):
        return None
    # One record is a strict prefix of the other — the first extra frame is the divergence.
    if len(seq_a) > len(seq_b):
        extra = env_a[n]
        return Divergence(
            index=n,
            seq=int(extra.get("seq", n)),
            kind_a=seq_a[n][0],
            kind_b=None,
            hash_a=seq_a[n][1],
            hash_b=None,
        )
    extra = env_b[n]
    return Divergence(
        index=n,
        seq=int(extra.get("seq", n)),
        kind_a=None,
        kind_b=seq_b[n][0],
        hash_a=None,
        hash_b=seq_b[n][1],
    )


def all_divergences(
    rec_a: Any, rec_b: Any, name_map: dict[str, str] | None = None
) -> list[FrameDiff]:
    """Every post-mapping frame difference between two records of the same topology, in seq order —
    the all-frames, name-map sibling of `first_divergence`. `name_map` is a committed old->new name
    map (see `load_name_map`); it is applied to record A's topology names only — the frame kind and,
    on `substrate.*` lifecycle frames, the name-valued fields (producer kinds in TriggerFired.factory
    and ProducerStarted.producer.kind, trigger/route ids, slot names, qualnames, and the RunStarted
    topology descriptor). An application frame's payload and the application-content subtrees inside a
    lifecycle frame (`resolved_input`, `firing_key`) are never rewritten, so a content value that
    happens to equal a renamed name is not masked. A pure rename reads as no difference; an empty or
    omitted map is a straight equivalence check.

    The comparison excludes exactly what `first_divergence` excludes: run_id, the instance ULIDs,
    measured_us, the producer ref reduced to its kind, error reprs sentinelled, and `t` (an envelope
    field, never compared). Each difference names the frame (`seq`) and the `field`. With an empty
    map the verdict matches `first_divergence`: the returned list is empty exactly when
    `first_divergence(rec_a, rec_b) is None` (same per-frame identity, same length).
    """
    name_map = name_map or {}
    env_a = load_envelopes(rec_a)
    env_b = load_envelopes(rec_b)
    diffs: list[FrameDiff] = []
    n = min(len(env_a), len(env_b))
    for i in range(n):
        ea, eb = env_a[i], env_b[i]
        seq = int(ea.get("seq", i))
        kind_a = name_map.get(str(ea.get("kind")), str(ea.get("kind")))
        kind_b = str(eb.get("kind"))
        if kind_a != kind_b:
            diffs.append(
                FrameDiff(
                    index=i,
                    seq=seq,
                    kind_a=kind_a,
                    kind_b=kind_b,
                    field="kind",
                    value_a=kind_a,
                    value_b=kind_b,
                )
            )
        pa = _apply_name_map(ea.get("kind"), _normalized_payload(ea), name_map)
        pb = _normalized_payload(eb)
        diffs.extend(_payload_field_diffs(i, seq, kind_a, kind_b, pa, pb))
    for i in range(n, len(env_a)):  # record A has frames B does not
        ea = env_a[i]
        kind_a = name_map.get(str(ea.get("kind")), str(ea.get("kind")))
        diffs.append(
            FrameDiff(
                index=i,
                seq=int(ea.get("seq", i)),
                kind_a=kind_a,
                kind_b=None,
                field="<frame-only-in-a>",
                value_a=kind_a,
                value_b=None,
            )
        )
    for i in range(n, len(env_b)):  # record B has frames A does not
        eb = env_b[i]
        diffs.append(
            FrameDiff(
                index=i,
                seq=int(eb.get("seq", i)),
                kind_a=None,
                kind_b=str(eb.get("kind")),
                field="<frame-only-in-b>",
                value_a=None,
                value_b=str(eb.get("kind")),
            )
        )
    return diffs


# ── helpers ──────────────────────────────────────────────────────────────────--
# The D-8 supplementary-metadata exclusion set (the equivalence relation's exact shape;
# documented in process/signals/0.2-rationale.md and technical_spec D-8). D-8 is "(event-kind
# sequence, DECISION-IDENTITY sequence, canonical payload hashes), supplementary metadata
# excluded" (product §D-8). On `substrate.*` lifecycle frames, the following are
# run-varying SUPPLEMENTARY noise, NOT decision identity, and are excluded from the
# comparison hash; without this, two runs of the SAME topology spuriously diverge:
#   - run_id, instance          fresh ULIDs / the run id (per-run identity)
#   - producer.{instance,parent} the subject ref's ULIDs (kind is kept — it IS identity)
#   - measured_us               wall-clock microseconds of a predicate call
#                               (PredicateQuarantined budget path) — a timing MEASUREMENT
#   - error                     a repr(exc) that can embed tmp paths / object addresses —
#                               normalized to a stable sentinel (the frame KIND already
#                               carries "a failure of this class happened here")
# The decision identity that IS kept: input_sha256, firing_key, reason, trigger_id/route_id,
# policy/decision, k (a config constant), view/seq (real positions). Application payloads
# are NEVER touched (their content IS the decision being compared).
_D8_DROP_KEYS = frozenset({"run_id", "instance", "measured_us"})
# Free-form diagnostic strings that embed a repr(exc) — a cross-run-varying tail (tmp
# paths, object addresses). Both `error` (InputBuildFailed/ProducerFailed/RunFinalised{
# kernel_error}/PredicateQuarantined{exception}) AND `finalisation_payload_dropped`'s
# raising-callback branch ("finalisation callback raised: <repr>") carry one. Normalized
# to a CLASS-PRESERVING sentinel (`<ValueError>`) so the error CLASS still localizes a
# divergence while the variable repr tail does not spuriously diverge two runs.
_D8_NORMALIZE_KEYS = frozenset({"error", "finalisation_payload_dropped"})

# An exception class name as it leads a repr(exc): `ValueError(...)`, or after a prefix
# like `finalisation callback raised: ValueError(...)`.
_EXC_CLASS_RE = re.compile(r"([A-Za-z_][A-Za-z0-9_.]*(?:Error|Exception|Warning|Interrupt))\b")


def _error_sentinel(value: Any) -> str:
    """A stable, class-preserving sentinel for a free-form error/diagnostic string: extract
    the first exception-class token and return `<ClassName>`; fall back to `<error>` when no
    class is recognisable. Class is decision-identity-ish (a different failure class IS a
    real divergence); the repr tail (paths/addresses) is supplementary."""
    if not isinstance(value, str):
        return "<error>"
    m = _EXC_CLASS_RE.search(value)
    return f"<{m.group(1)}>" if m else "<error>"


def _d8_normalize_lifecycle(payload: Any) -> Any:
    """Normalize a substrate.* lifecycle payload for D-8: drop the run-varying supplementary
    keys (run_id/instance/measured_us), reduce any `producer` ref to {kind}, and replace
    free-form error/diagnostic reprs (`error`, `finalisation_payload_dropped`) with a
    class-preserving sentinel. Lifecycle payloads are flat (no recursion needed); the
    decision-identity fields (input_sha256/firing_key/reason/k/...) are kept."""
    if not isinstance(payload, dict):
        return payload
    out: dict[str, Any] = {}
    for key, value in payload.items():
        if key in _D8_DROP_KEYS:
            continue
        if key == "producer" and isinstance(value, dict):
            out[key] = {"kind": value.get("kind")}
        elif key in _D8_NORMALIZE_KEYS:
            out[key] = _error_sentinel(value)  # class-preserving; repr tail is supplementary
        else:
            out[key] = value
    return out


def _normalized_payload(env: dict[str, Any]) -> Any:
    """The D-8 comparison payload for a frame: a substrate.* lifecycle payload with the run-varying
    identity normalized away (`_d8_normalize_lifecycle`), an application payload verbatim (its
    content IS the decision being compared). The exclusion set is exactly first_divergence's —
    run_id/instance/measured_us dropped, producer reduced to {kind}, error reprs sentinelled — so a
    field-level comparison built on this excludes what first_divergence excludes."""
    payload = env.get("payload")
    if str(env.get("kind", "")).startswith("substrate."):
        return _d8_normalize_lifecycle(payload)
    return payload


def frame_sort_key(env: dict[str, Any]) -> str:
    """A per-frame sort key stable across runs: the frame kind plus its D-8-normalized payload.
    An order-invariant characterization pin sorts a legitimately-reordered frame multiset by this
    key, so the same multiset sorts into the same order every run. Sorting on the raw payload is
    unstable, because a substrate.* lifecycle payload carries the per-run instance ULID, which
    sorts before `kind` and randomizes the order of same-kind frames — the startup Producer
    cohort's ProducerStarted frames, say. Normalizing the payload first (dropping the ULID,
    reducing a producer ref to its kind) keys the sort on decision identity, the basis the
    comparison itself uses."""
    return json.dumps(
        [env.get("kind"), _normalized_payload(env)],
        sort_keys=True,
        ensure_ascii=False,
        default=str,
    )


def _payload_hash(env: dict[str, Any]) -> str:
    """The canonical decision-identity hash for D-8 comparison. For a substrate.* frame the
    kernel-minted run identity is normalized away; an APPLICATION frame's payload is hashed
    verbatim (its content IS the decision being compared)."""
    return content_hash(_normalized_payload(env))


_MISSING = object()  # distinguishes a key absent on one side from a key present with value None


# The application-content subtrees that live INSIDE a substrate.* lifecycle frame: a Producer's
# resolved input (TriggerFired.resolved_input) and the PerKey key (firing_key). Their content is
# the decision being compared, not a topology name, so the name map must not rewrite it — a value
# there that happens to equal a renamed name is application content, and a change to it is a real
# divergence, not a rename. Everything else a lifecycle frame carries is structural (names, ids,
# the RunStarted descriptor, hashes).
_NAME_MAP_SKIP_KEYS = frozenset({"resolved_input", "firing_key"})


def _apply_name_map(kind: Any, payload: Any, name_map: dict[str, str]) -> Any:
    """Apply an old->new name map to the topology names in ONE frame's payload. Names appear only on
    `substrate.*` lifecycle frames (producer kinds in `factory` / `producer.kind` / the RunStarted
    descriptor, trigger ids, route ids, slot names, qualnames). An APPLICATION frame's payload is
    content, never a name, so it is returned untouched — otherwise a payload value that happened to
    equal a renamed name would be masked. Within a lifecycle frame the application-content subtrees
    (`resolved_input`, `firing_key`) are skipped for the same reason. Dict keys are left as-is. An
    empty map is the identity."""
    if not name_map or not str(kind).startswith("substrate."):
        return payload
    return _map_names(payload, name_map)


def _map_names(value: Any, name_map: dict[str, str], key: str | None = None) -> Any:
    """Recursively rewrite name-valued strings in a lifecycle payload, skipping the
    application-content subtrees named in `_NAME_MAP_SKIP_KEYS`."""
    if key in _NAME_MAP_SKIP_KEYS:
        return value
    if isinstance(value, str):
        return name_map.get(value, value)
    if isinstance(value, dict):
        return {k: _map_names(v, name_map, k) for k, v in value.items()}
    if isinstance(value, list):
        return [_map_names(v, name_map, key) for v in value]
    return value


def _payload_field_diffs(
    index: int, seq: int, kind_a: str | None, kind_b: str | None, pa: Any, pb: Any
) -> list[FrameDiff]:
    """The field-level differences between two already-normalized, already-mapped payloads. Two
    dicts are compared key by key (a key on one side only is a difference, None on the other);
    anything else is compared whole under the field name "payload"."""
    if pa == pb:
        return []
    if isinstance(pa, dict) and isinstance(pb, dict):
        out: list[FrameDiff] = []
        for key in sorted(set(pa) | set(pb)):
            va = pa.get(key, _MISSING)
            vb = pb.get(key, _MISSING)
            if va != vb:
                out.append(
                    FrameDiff(
                        index=index,
                        seq=seq,
                        kind_a=kind_a,
                        kind_b=kind_b,
                        field=key,
                        value_a=None if va is _MISSING else va,
                        value_b=None if vb is _MISSING else vb,
                    )
                )
        return out
    return [
        FrameDiff(
            index=index,
            seq=seq,
            kind_a=kind_a,
            kind_b=kind_b,
            field="payload",
            value_a=pa,
            value_b=pb,
        )
    ]


def load_name_map(path: Path | str) -> dict[str, str]:
    """Read a committed old->new name map: a flat JSON object of {"<old name>": "<new name>"}. An
    empty object is a straight equivalence check. Raises ValueError if the file is not a flat
    string->string object."""
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    if not isinstance(data, dict) or not all(
        isinstance(k, str) and isinstance(v, str) for k, v in data.items()
    ):
        raise ValueError(f"name map at {path} must be a flat JSON object of string->string")
    return data


# spec-audit: 2026-09-01


# ─────────────────────────────────────────────────────────────────────────────
# Narration (was record_narrate.py). Pure-prose projection of the causal beats
# of a run — one line per substrate.* beat + every application event. Default
# render suppresses the lifecycle-bracketing noise; `lifecycle=True` recovers it.
# ─────────────────────────────────────────────────────────────────────────────

# Lifecycle bracketing suppressed by default — implied by the trigger beat + the work event.
_LIFECYCLE_NOISE = frozenset(
    {
        PRODUCER_STARTED,
        PRODUCER_COMPLETED,
        INJECTION_APPLIED,
    }
)

# Large / structural payload fields elided from the one-line field summary.
_ELIDE = frozenset({"topology", "schemas", "baseline", "config", "raw_payload", "producer"})


class NarrationLine(Struct, frozen=True):
    """One narrated beat. `seq` cites the event, `kind` is its raw event kind (so a consumer
    can filter or style by kind), `text` is the rendered prose."""

    seq: int
    kind: str
    text: str


class NarrationSummary(Struct, frozen=True):
    """A one-glance digest of a run record. `finalised` is whether the run reached a terminal
    substrate.RunFinalised; `final_reason` is its reason (None for an ordinary finalise, e.g.
    "view_failure" for a failed one). The failure counts are the authoring-failure tally a
    finalised-but-broken run hides behind a clean status line. `application_events` maps each
    non-substrate.* kind to its count — the work the topology actually produced."""

    finalised: bool
    final_reason: str | None
    total_events: int
    producers_started: int
    producers_completed: int
    producers_cancelled: int
    producers_failed: int
    input_build_failures: int
    predicate_quarantines: int
    invalid_emissions: int
    application_events: dict[str, int]


def _short(value: Any, *, limit: int = 50) -> str:
    """A compact ONE-LINE rendering of a payload value — embedded newlines/tabs escaped (a
    free-text field like a code chunk must not break the one-beat-per-line contract, which
    legibility AND grep-ability both rest on), long strings truncated, long lists shown as a
    count, so a single field never blows out or wraps the line."""
    if isinstance(value, (list, tuple)):
        # repr already escapes newlines inside contained strings, so the line stays single.
        return repr(list(value)) if len(value) <= 4 else f"[{len(value)} items]"
    text = value if isinstance(value, str) else str(value)
    text = text.replace("\n", "\\n").replace("\r", "\\r").replace("\t", "\\t")
    return text if len(text) <= limit else text[: limit - 3] + "..."


def _producer_kind(ref: ProducerRef | None) -> str:
    """The legible producer identity for narration — the kind (the role), not the instance id
    (instance ids are ULIDs; the seq citation already disambiguates two beats of one kind)."""
    return "?" if ref is None else ref.kind


def _fields(payload: Any, *, drop: frozenset[str] = frozenset()) -> str:
    """The salient `k=v` fields of an application (or unknown substrate.*) payload. Such a payload
    is arbitrary decoded JSON, so a value that is not an object has no fields to list."""
    if not isinstance(payload, dict):
        return ""
    bits = [f"{k}={_short(v)}" for k, v in payload.items() if k not in _ELIDE and k not in drop]
    return ", ".join(bits)


# ── per-kind beat renderers (typed lifecycle payload) -> prose ──────────────────────────────
def _run_started(p: RunStarted) -> str:
    return f"Run started (run_id={p.run_id})." if p.run_id else "Run started."


def _trigger_fired(p: TriggerFired) -> str:
    if p.trigger_id == INITIAL_TRIGGER_ID:
        return f"Initial trigger starts {p.factory}."
    on_key = "" if p.firing_key in (None, INITIAL_TRIGGER_ID) else f" on key={p.firing_key}"
    return f"Trigger {p.trigger_id} fired{on_key} -> starts {p.factory}."


def _producer_cancelled(p: ProducerCancelled) -> str:
    return f"{_producer_kind(p.producer)} cancelled."


def _producer_failed(p: ProducerFailed) -> str:
    return f"{_producer_kind(p.producer)} FAILED: {p.error}"


def _input_build_failed(p: InputBuildFailed) -> str:
    who = p.trigger_id or p.route_id or "?"
    return f"Input build failed for {who}: {p.error}"


def _predicate_quarantined(p: PredicateQuarantined) -> str:
    tail = f" -- {p.error}" if p.error else ""
    return f"Predicate quarantined (trigger {p.trigger_id}): {p.reason}{tail}"


def _invalid_emission(p: ProducerEmittedInvalidEvent) -> str:
    at = f" at {p.at_path}" if p.at_path else ""
    return f"{_producer_kind(p.producer)} emitted an invalid event: {p.reason}{at}"


def _termination_matched(p: TerminationMatched) -> str:
    if p.decision == Decision.PAUSE_AWAIT_INPUT.value:
        # the load-bearing fact about a pause is WHAT input it awaits (review #26) — render the
        # typed resume_condition, not a bare "pause-await-input".
        cond = p.resume_condition
        return f"Run paused -- awaiting: {cond}." if cond else "Run paused -- awaiting input."
    return f"Termination matched: {p.decision}."


def _run_finalised(p: RunFinalised) -> str:
    return f"Run finalised ({p.reason})." if p.reason else "Run finalised."


def _producer_started(p: ProducerStarted) -> str:
    return f"{_producer_kind(p.producer)} started."


def _producer_completed(p: ProducerCompleted) -> str:
    return f"{_producer_kind(p.producer)} completed."


def _injection_applied(p: InjectionApplied) -> str:
    return f"injection -> slot {p.target_input_slot} (route {p.route_id})."


# kind -> its renderer; each takes the lifecycle Struct `Record.events()` decodes that kind to
# (`Any` here because the table mixes twelve parameter types).
_BEATS: dict[str, Callable[[Any], str]] = {
    RUN_STARTED: _run_started,
    TRIGGER_FIRED: _trigger_fired,
    PRODUCER_CANCELLED: _producer_cancelled,
    PRODUCER_FAILED: _producer_failed,
    INPUT_BUILD_FAILED: _input_build_failed,
    PREDICATE_QUARANTINED: _predicate_quarantined,
    PRODUCER_EMITTED_INVALID: _invalid_emission,
    TERMINATION_MATCHED: _termination_matched,
    RUN_FINALISED: _run_finalised,
    PRODUCER_STARTED: _producer_started,
    PRODUCER_COMPLETED: _producer_completed,
    INJECTION_APPLIED: _injection_applied,
}


def _render(event: Event) -> str:
    beat = _BEATS.get(event.kind)
    if beat is not None:
        return beat(event.payload)
    if event.kind.startswith("substrate."):
        # An unknown substrate.* kind (forward-compat): name it, summarise its payload, never
        # drop it silently.
        fields = _fields(event.payload)
        short = event.kind.removeprefix("substrate.")
        return f"{short} ({fields})" if fields else short
    # An application event — the work. "<producer> -> <Kind> (<salient fields>)".
    fields = _fields(event.payload)
    head = f"{_producer_kind(event.producer)} -> {event.kind}"
    return f"{head} ({fields})" if fields else head


def narrate(
    record: Record | Path | str | Iterable[dict[str, Any]], *, lifecycle: bool = False
) -> Iterator[NarrationLine]:
    """Narrate a run record beat by beat. By default suppresses the lifecycle bracketing
    (ProducerStarted / ProducerCompleted / InjectionApplied); `lifecycle=True` includes it.
    Yields a NarrationLine per narrated event, in seq order (the log's total order)."""
    for event in Record.of(record).events():
        if not lifecycle and event.kind in _LIFECYCLE_NOISE:
            continue
        yield NarrationLine(seq=event.seq, kind=event.kind, text=_render(event))


def narration_summary(record: Record | Path | str | Iterable[dict[str, Any]]) -> NarrationSummary:
    """A one-glance digest of a run record: did it finalise, how many producers ran, how many
    failed, and what application events it produced. A finalised run with a nonzero failure
    tally is a finalised-but-broken run — the count makes that legible."""
    counts = dict.fromkeys(
        (
            PRODUCER_STARTED,
            PRODUCER_COMPLETED,
            PRODUCER_CANCELLED,
            PRODUCER_FAILED,
            INPUT_BUILD_FAILED,
            PREDICATE_QUARANTINED,
            PRODUCER_EMITTED_INVALID,
        ),
        0,
    )
    app: dict[str, int] = {}
    finalised = False
    final_reason: str | None = None
    total = 0
    for event in Record.of(record).events():
        total += 1
        kind = event.kind
        if kind in counts:
            counts[kind] += 1
        elif kind == RUN_FINALISED:
            finalised = True
            final_reason = str(event.payload.reason) if event.payload.reason else None
        elif not kind.startswith("substrate."):
            app[kind] = app.get(kind, 0) + 1
    return NarrationSummary(
        finalised=finalised,
        final_reason=final_reason,
        total_events=total,
        producers_started=counts[PRODUCER_STARTED],
        producers_completed=counts[PRODUCER_COMPLETED],
        producers_cancelled=counts[PRODUCER_CANCELLED],
        producers_failed=counts[PRODUCER_FAILED],
        input_build_failures=counts[INPUT_BUILD_FAILED],
        predicate_quarantines=counts[PREDICATE_QUARANTINED],
        invalid_emissions=counts[PRODUCER_EMITTED_INVALID],
        application_events=app,
    )


# ─────────────────────────────────────────────────────────────────────────────
# Bind the inspection queries to `Record` as methods (r4:927: "inspection queries
# as methods"). Each function already accepts a `Record | Path | str | Iterable[dict]`
# as its first argument, so `record.method(...)` binds `self` as that first argument
# and keeps the module-level call shape too.
# ─────────────────────────────────────────────────────────────────────────────

Record.topology_graph = topology_graph  # type: ignore[attr-defined]
Record.run_graph = run_graph  # type: ignore[attr-defined]
Record.narrate = narrate  # type: ignore[attr-defined]
Record.narration_summary = narration_summary  # type: ignore[attr-defined]
Record.explain_producer = explain_producer  # type: ignore[attr-defined]
Record.trace_ancestry = trace_ancestry  # type: ignore[attr-defined]
Record.view_at = view_at  # type: ignore[attr-defined]
Record.decisions_between = decisions_between  # type: ignore[attr-defined]
