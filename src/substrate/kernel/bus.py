# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The Bus — the specification's central object (technical §6.1, §6.2, §8).

The Bus is the single writer. It owns admission (the credit-gated inbox the Producer
tasks submit to), the submission path, the writer loop that drives the run, the sequence
counter, the six-step append cycle, the one append path, and the control queue. One
instance per run. The Runtime keeps the run lifecycle, Producer-task supervision, locking
and termination; it constructs the Bus, hands it the run, and delegates each event to it.

Admission is the credit semaphore plus the inbox; the Bus owns both (card 372 dissolved the
former per-run state bag onto its two deciders — the admission/sequencing/cycle/firing fields onto the
Bus here, the outcome and identity fields onto the Runtime). Lifecycle messages skip the
semaphore, so a full admission queue cannot starve the writer's own bookkeeping.

The writer loop coordinates three jobs the Runtime owns — starting scheduled Producers,
consulting the TerminationPolicy, and the stuck-quiescent guard — plus the off-bus
writer-stats sidecar; it also reads and writes the run's phase and last/final-event
pointers, which the Runtime owns. The Bus reaches all of these through a back-reference to
the Runtime.

The six steps (kernel + tech §6.2), all synchronous, no awaits, one as-of-N snapshot:
  1 validate/resolve  2 seq+append  3 update Views  4 stage Routes
  5 evaluate Predicates / fire Triggers  6 drain the control queue FIFO.
Cascade-generated control events go on the Bus's `control` deque and run their own full
cycle in step 6, in FIFO generation order (Decision #25).
"""

from __future__ import annotations

import asyncio
import time
from collections import deque
from collections.abc import Sequence
from dataclasses import dataclass
from types import MappingProxyType
from typing import TYPE_CHECKING, Any

import msgspec
from msgspec import Struct
from ulid import ULID

from ..constants import (
    BLOB_THRESHOLD_BYTES,
    LIFECYCLE_SCHEMA_VERSION,
    INJECTION_APPLIED,
    INPUT_BUILD_FAILED,
    PREDICATE_QUARANTINED,
    PRODUCER_CANCELLED,
    PRODUCER_COMPLETED,
    PRODUCER_EMITTED_INVALID,
    PRODUCER_FAILED,
    PRODUCER_STARTED,
    RUN_FINALISED,
    TRIGGER_FIRED,
    InvalidReason,
    RunFailureReason,
    is_reserved,
)
from ..encoding import SafeCanonical, content_hash, safe_raw, try_canonical
from ..errors import InputTypeError, ReentrantAppendError, describe_error
from ..record.inputs import check_input
from ..protocols import TriggerContext
from ..record.sidecar import DiagnosticSidecar
from ..types import Event, ProducerRef, Subscription
from .runstate import RunPhase
from .triggers import Logical

if TYPE_CHECKING:
    from ..record.record import RecordWriter
    from .runtime import Runtime
    from .topology import Registration


# Consecutive fully-quiescent idle polls where the policy still returns CONTINUE before the
# run is declared STUCK (the silent-hang guard). Two polls is unambiguous: with logical
# cooldowns true quiescence is terminal — no event can arrive to clear it — so a second
# confirming poll just rules out a transient first read.
_STUCK_QUIESCENT_POLLS = 2


@dataclass(frozen=True)
class _Emission:
    """A Producer payload emission (credit-gated)."""

    producer: dict[str, Any]
    obj: Any


@dataclass(frozen=True)
class _Lifecycle:
    """A runtime control-plane event (bypasses credits)."""

    kind: str
    payload: dict[str, Any]


def build_envelope(
    seq: int,
    kind: str,
    schema: str,
    producer: dict[str, Any] | None,
    t: float,
    payload: Any,
) -> dict[str, Any]:
    """The one on-disk envelope shape (technical §3.4): the six fields in canonical key order.
    Every frame the kernel writes — the cycle's normal path, the failure terminals, and
    `append_at_rest` outside any run — is built here, so the frame layout has a single home and
    cannot drift site to site."""
    return {
        "seq": seq,
        "kind": kind,
        "schema": schema,
        "producer": producer,
        "t": t,
        "payload": payload,
    }


class _SubscriptionIndex:
    """The subscription dispatch index over one fixed list of subscribers (technical §6.5;
    card 370). Built once per run from the Registration; `select(event)` returns the ordinals
    of exactly the subscribers whose `Subscription.matches(event)` is True — the same set, in
    ascending (registration) order, the per-event scan selected by calling `matches` on every
    subscriber, so the cost per event follows the matches, not the number registered.

    A subscription is filed under each event kind in its `kinds` and under each id in its
    `producers`. `Subscription.matches` (types.py:104) keys on exactly those — the event's
    kind, or its Producer's kind or instance against the `producers` set — and on nothing
    else, so the index is exact: no residual `matches` call is needed in the hot loop.
    Per-event lookup touches at most three buckets (the event's kind, its Producer's kind, its
    Producer's instance); a subscriber filed under more than one is deduped and the merged
    ordinals re-sorted so registration order holds (each individual bucket is already ascending
    and unique, so the common one-bucket case returns it unchanged)."""

    __slots__ = ("_by_kind", "_by_producer")

    def __init__(self, subscriptions: Sequence[Subscription]) -> None:
        by_kind: dict[str, list[int]] = {}
        by_producer: dict[str, list[int]] = {}
        for ordinal, sub in enumerate(subscriptions):
            for kind in sub.kinds:
                by_kind.setdefault(kind, []).append(ordinal)
            for producer in sub.producers:
                by_producer.setdefault(producer, []).append(ordinal)
        self._by_kind = by_kind
        self._by_producer = by_producer

    def select(self, event: Event) -> list[int]:
        """The ordinals matching `event`, ascending. The three cycle loops iterate this
        read-only; a returned bucket is the index's own list (not copied) in the hot path."""
        kind_bucket = self._by_kind.get(event.kind)
        p = event.producer
        if p is None:
            return kind_bucket if kind_bucket is not None else []
        by_producer = self._by_producer
        prod_kind_bucket = by_producer.get(p.kind)
        # instance and kind only collide pathologically (instances are ULIDs); the guard keeps
        # a subscriber filed under that one string from being counted twice.
        prod_inst_bucket = by_producer.get(p.instance) if p.instance != p.kind else None
        buckets = [b for b in (kind_bucket, prod_kind_bucket, prod_inst_bucket) if b]
        if not buckets:
            return []
        if len(buckets) == 1:
            return buckets[0]
        seen: set[int] = set()
        merged: list[int] = []
        for bucket in buckets:
            for ordinal in bucket:
                if ordinal not in seen:
                    seen.add(ordinal)
                    merged.append(ordinal)
        merged.sort()
        return merged


class Bus:
    """The single writer for one run: admission, submission, the writer loop, the sequence
    counter, the six-step append cycle, the append path, and the firing state. One instance
    per run.

    Owns the admission/sequencing/cycle/firing fields (card 372, dissolved off the per-run bag):
    the credit-gated `inbox`, the `credits` semaphore, the writer-internal `control` FIFO,
    the `scheduled` queue; the dense `next_seq` counter, the `in_cycle` reentrancy guard, the
    cross-cycle `staged` Route messages; the kind `counts`, `inflight`/`started_total`/
    `ended_total`, the predicate `quarantined`/`pred_violations`, the trigger cooldown match
    counters, and the per-run firing-policy state (`fired`, `seen`). The run's phase and
    last/final-event pointers belong to the Runtime; the Bus reaches them through
    `self._runtime`."""

    def __init__(
        self,
        reg: Registration,
        record: RecordWriter,
        runtime: Runtime,
        *,
        budget_us: int,
        hysteresis_k: int,
        admission_bound: int,
        poll_s: float,
        diagnostics: DiagnosticSidecar | None = None,
    ) -> None:
        self._reg = reg
        self._record = record
        # Back-reference to the Runtime for the three run-lifecycle jobs the writer loop
        # drives but does not own — starting scheduled Producers, consulting the
        # TerminationPolicy, the stuck-quiescent guard — plus the off-bus writer-stats
        # sidecar, and the run's phase / last / final-event pointers the Runtime owns.
        self._runtime = runtime
        self._budget_us = budget_us
        self._hysteresis_k = hysteresis_k
        # ── the per-run admission / sequencing / cycle / firing state (card 372) ──
        # Admission: the credit-gated inbox (Producer emissions + control), the credit
        # semaphore (its pool = the admission bound), the writer-internal control FIFO drained
        # in append-cycle step 6, and the schedule queue of Producers awaiting a task.
        self.admission_bound = admission_bound
        self.poll_s = poll_s
        self.inbox: asyncio.Queue[Any] = asyncio.Queue()
        self.credits = asyncio.Semaphore(admission_bound)
        self.control: deque[Any] = deque()
        self.scheduled: list[tuple[str, Any, str, str | None]] = []
        # Sequencing: the dense seq counter, the reentrancy guard, the cross-cycle staged
        # Route messages (persistent across cycles by kernel Decision #8).
        self.next_seq = 0
        self.in_cycle = False
        self.staged: dict[str, Any] = {}
        # Bookkeeping: kind counts, the in-flight / started / ended totals, the predicate
        # quarantine set and per-trigger budget-violation counters, the trigger cooldown
        # match counters.
        self.counts: dict[str, int] = {}
        self.inflight = 0
        self.started_total = 0
        self.ended_total = 0
        self.quarantined: set[int] = set()
        self.pred_violations: dict[int, int] = {}
        self.trigger_match_count: dict[int, int] = {}
        self.trigger_last_fired_match: dict[int, int] = {}
        # Per-run firing-policy state, keyed by Trigger index (card 369; moved off
        # Once._fired / PerKey._seen so a firing policy is a frozen, reusable description).
        # `fired` holds the Trigger indices whose Once has fired; `seen[idx]` holds the
        # canonical keys PerKey has admitted for that Trigger. Fresh per run and per resume.
        self.fired: set[int] = set()
        self.seen: dict[int, set[bytes]] = {}
        # Off-bus diagnostic sink (§3.8). None when disabled — and when None its feed is
        # NEVER called, so the bus log is bit-identical with diagnostics on or off
        # (conformance check 14). It is fed AFTER the predicate decision, buffered, and
        # never touches the appended frame's bytes.
        self._diag = diagnostics
        # Subscription dispatch index (technical §6.5; card 370), built ONCE here from the
        # Registration — Views, Routes and Triggers are fixed for the run. Each cycle looks up
        # the subscribers an event matches instead of scanning every subscriber and calling
        # Subscription.matches on each. `select` returns registration-order ordinals; the loops
        # recover their subscriber by ordinal — the Views by name/object through `_view_items`,
        # the Routes and Triggers by index into `reg.routes`/`reg.triggers` (the Trigger ordinal
        # IS the enumerate index the per-run state dicts are keyed on). Same subscribers, same
        # order as the scan, so every recorded frame stays byte-identical. (At stage 5 the index
        # moves to the frozen Topology constructor, as the design paper's end state has it.)
        self._view_items = list(reg.views.items())
        self._view_index = _SubscriptionIndex([v.subscription for _, v in self._view_items])
        self._route_index = _SubscriptionIndex([r.subscription for r in reg.routes])
        self._trigger_index = _SubscriptionIndex([t.subscription for t in reg.triggers])

    # ── admission & submission (technical §6.1) ─────────────────────────────────
    async def _submit_emission(self, ref: dict[str, Any], obj: Any) -> None:
        if self.in_cycle:  # reentrancy guard (technical §6.2)
            raise ReentrantAppendError(
                "submit() reached synchronously from inside the append cycle"
            )
        await self.credits.acquire()
        self.inbox.put_nowait(_Emission(ref, obj))

    # ── the writer loop (technical §6.1) ────────────────────────────────────────
    async def _writer_loop(self) -> None:
        rt = self._runtime
        stuck_quiescent = 0  # consecutive idle polls where the run is fully quiescent yet the
        # TerminationPolicy will not finalise (CONTINUE) — the silent-hang signature.
        while rt._phase is RunPhase.RUNNING:
            try:
                msg = await asyncio.wait_for(self.inbox.get(), timeout=self.poll_s)
            except asyncio.TimeoutError:
                # Quiescence (kernel §"Quiescence, defined"): no running Producers, empty
                # admission + control queues, no true-and-unfired Trigger, no pending
                # wall-clock cooldown. With logical cooldowns (v0.1 default) the
                # true-and-unfired clause is vacuous — Triggers fire only on appends, and
                # with no Producers and empty queues no further append can occur, so none can
                # mature. Wall-clock-cooldown pending-timer quiescence is deferred.
                if self.inflight == 0 and self.inbox.empty() and not self.control:
                    rt._consult_termination(None, quiescent=True)
                    # STUCK-QUIESCENCE GUARD (turns a silent hang into a loud signal): the run
                    # is fully quiescent (no inflight Producer, no queued/control work, no
                    # wall-clock cooldown) yet the policy returned CONTINUE — so NOTHING can ever
                    # produce another event and the run can never finalise. The canonical cause
                    # is a resumable run whose terminal is all_completed (restored started>ended
                    # across the pause makes completed>=started unmeetable). Rather than spin
                    # forever, surface it as a recorded kernel error and fail the run (the
                    # detection is robust because true quiescence with logical cooldowns is
                    # terminal — no event can arrive to clear it).
                    if rt._phase is RunPhase.RUNNING:
                        stuck_quiescent += 1
                        if stuck_quiescent >= _STUCK_QUIESCENT_POLLS:
                            rt._fail_stuck_quiescent()
                            break
                continue
            stuck_quiescent = 0  # any inbound work clears the stuck-quiescence streak
            # BATCH DRAIN (perf): one `await inbox.get()` wakes the writer; then drain every
            # item ALREADY ready (get_nowait) into a batch and process the whole batch before
            # awaiting again — amortizing the per-event event-loop round-trip. This changes
            # only the WAKE granularity: the single writer still processes items strictly in
            # FIFO/seq order, one append cycle each (control-queue step-6 still drains inside
            # each cycle), credits are still released per emission as it is taken, and
            # quiescence is still detected on the idle-timeout path (only reached when the
            # inbox blocks, i.e. is empty). Total order, backpressure, step-6, and quiescence
            # are all preserved; only the asyncio hop is batched.
            batch = [msg]
            while True:
                try:
                    batch.append(self.inbox.get_nowait())
                except asyncio.QueueEmpty:
                    break
            for i, item in enumerate(batch):
                if rt._phase is not RunPhase.RUNNING:
                    # a mid-batch finalise/fail (e.g. view-failure) stops processing; release
                    # credits for the UNPROCESSED emissions so no Producer task is left blocked
                    # on a credit during the run()-finally cancellation gather.
                    for rest in batch[i:]:
                        if isinstance(rest, _Emission):
                            self.credits.release()
                    break
                if isinstance(item, _Emission):
                    self.credits.release()  # release as the emission is taken (backpressure)
                self.cycle(item)
                rt._flush_scheduled()
                if rt._last_event is not None:
                    rt._consult_termination(rt._last_event, quiescent=False)
            # Writer-stats sample: BETWEEN batches (off the hot path), only when enabled.
            # Sampling/I/O here never touches the appended frame's bytes (check 14).
            if rt._stats is not None:
                rt._stats.sample(
                    {
                        "at_seq": self.next_seq - 1,
                        "admission_depth": self.inbox.qsize(),
                        "control_queue_depth": len(self.control),
                        "started_total": self.started_total,
                        "ended_total": self.ended_total,
                        "quarantined_count": len(self.quarantined),
                    }
                )

    # ── the append cycle (technical §6.2) ───────────────────────────────────────
    def cycle(self, pending: _Emission | _Lifecycle) -> None:
        # Once the run is finalised (terminal RunFinalised appended), no further event
        # may be appended — RunFinalised is terminal and last-if-present (RUN-BOUNDARY /
        # VIEW-FAILURE TERMINAL). A view-failure can finalise mid-cascade while control
        # events are still queued; drop them rather than append-after-terminal.
        if self._runtime._phase.is_terminal:
            return
        self.in_cycle = True
        try:
            kind, schema, env_producer, disk_payload, memory_payload = self._resolve(
                pending
            )  # step 1
            event = self._emit(kind, schema, env_producer, disk_payload, memory_payload)  # step 2
            self._track_lifecycle(event)
            for ordinal in self._view_index.select(event):  # step 3
                vname, view = self._view_items[ordinal]
                try:
                    view.update(event)
                except Exception as exc:  # noqa: BLE001 — §6.3: a View raising in update() is fatal
                    self._view_failure(vname, event.seq, exc)
                    return
            self._stage_routes(event)  # step 4
            self._eval_triggers(event, event.seq)  # step 5
        finally:
            self.in_cycle = False
        while self.control:  # step 6
            self.cycle(self.control.popleft())

    def _append(
        self,
        kind: str,
        schema: str,
        producer: dict[str, Any] | None,
        payload: Any,
    ) -> dict[str, Any]:
        """The one append path (technical §6.2 step 2 / §8, "exactly one append path"): assign the
        next dense seq, build the envelope, write the frame, advance the counter. The sole site
        that advances `next_seq` during a run — the normal emit and every failure terminal route
        through here. Returns the written envelope so the caller builds the typed Event (or nothing)
        from the same seq and t.

        `next_seq` advances AFTER the write: an append that raises (FrameTooLargeError) must not
        consume a seq, or the next frame leaves a gap that makes the whole record unreadable (lens
        audit F020, probe: a 2 MB injected event). This is the sole bookkeeping the append path
        owns; counts and the last/final-event pointers belong to each caller."""
        seq = self.next_seq
        envelope = build_envelope(seq, kind, schema, producer, time.time(), payload)
        self._record.append(envelope)
        self.next_seq = seq + 1
        return envelope

    def _emit(
        self,
        kind: str,
        schema: str,
        env_producer: dict[str, Any] | None,
        disk_payload: Any,
        memory_payload: Any,
    ) -> Event:
        """The normal emit: append the envelope through the one append path, build the typed Event
        ONCE from the same seq and t, update counts and the last/final-event pointers. Returns the
        Event.

        disk_payload goes into the envelope written to the record — it may be a BlobRef
        stub for oversized payloads.  memory_payload goes into the Event object fed to
        views, routes, and triggers — it is always the full inline data, so downstream
        consumers never see a blob stub where they expect real fields."""
        envelope = self._append(kind, schema, env_producer, disk_payload)
        event = Event(
            seq=envelope["seq"],
            kind=kind,
            schema=schema,
            producer=ProducerRef(**env_producer) if env_producer else None,
            t=envelope["t"],
            payload=memory_payload,
        )
        self.counts[kind] = self.counts.get(kind, 0) + 1
        self._runtime._last_event = event
        self._runtime._final_event = event
        return event

    def _resolve(
        self, pending: _Emission | _Lifecycle
    ) -> tuple[str, str, dict[str, Any] | None, Any, Any]:
        """Returns (kind, schema, env_producer, disk_payload, memory_payload).
        disk_payload goes into the envelope on the record; memory_payload goes into the
        Event object fed to views, routes, and triggers.  They differ only when the
        payload exceeds the blob threshold — the disk side gets a BlobRef stub, the
        memory side keeps the full inline data."""
        if isinstance(pending, _Lifecycle):
            # Externally injected events (resume_event, inject_event: any kind outside the
            # reserved namespace) carry payloads from outside the topology; an oversized one is
            # offloaded like an emission (lens audit F019: a 100 KB resume_event was written
            # inline, a 2 MB one failed the frame). The kernel's own lifecycle frames are small
            # by construction and skip the extra canonicalization.
            if not is_reserved(pending.kind):
                sc = try_canonical(pending.payload)
                if sc.ok:
                    disk_payload, _ = self._maybe_offload(sc)
                    return (
                        pending.kind,
                        f"{pending.kind}@{LIFECYCLE_SCHEMA_VERSION}",
                        None,
                        disk_payload,
                        pending.payload,
                    )
            return (
                pending.kind,
                f"{pending.kind}@{LIFECYCLE_SCHEMA_VERSION}",
                None,
                pending.payload,
                pending.payload,
            )
        # a Producer emission — validate at the bus boundary (technical §8.1)
        ref = pending.producer
        obj = pending.obj
        reg = self._reg.producer_kinds.get(ref["kind"])
        event_kind = type(obj).__name__
        invalid: InvalidReason | None = None
        at_path: str | None = None
        if reg is None or not isinstance(obj, Struct) or is_reserved(event_kind):
            invalid = InvalidReason.UNKNOWN_KIND
        elif event_kind not in reg.schemas or not isinstance(obj, reg.schemas[event_kind][0]):
            invalid = (
                InvalidReason.UNKNOWN_KIND
                if event_kind not in reg.schemas
                else InvalidReason.SCHEMA_VIOLATION
            )
        if invalid is None:
            # Guarded canonicalization (the shared sanitize-or-log path): a non-canonical
            # emission becomes a recorded ProducerEmittedInvalidEvent, never a crash.
            sc = try_canonical(obj)
            if sc.ok:
                version = reg.schemas[event_kind][1]  # type: ignore[union-attr]
                # Blob-offload oversized payloads BEFORE framing (technical §3.7 / §3.3):
                # write-ahead the blob, replace the disk payload with a BlobRef. Frames
                # stay bounded; the in-memory payload keeps the full data so triggers and
                # views always see the real fields.
                disk_payload, memory_payload = self._maybe_offload(sc)
                return event_kind, f"{event_kind}@{version}", ref, disk_payload, memory_payload
            invalid, at_path = sc.reason, sc.at_path
            raw = sc.raw
        else:
            raw = safe_raw(obj)
        wrapper: dict[str, Any] = {"reason": invalid, "raw_payload": raw, "producer": ref}
        if at_path is not None:
            wrapper["at_path"] = at_path
        # `raw` is canonical-safe by construction (safe_raw); an oversized one is offloaded.
        wsc = try_canonical(wrapper)
        disk_wrapper = self._maybe_offload(wsc)[0] if wsc.ok else wrapper
        return (
            PRODUCER_EMITTED_INVALID,
            f"{PRODUCER_EMITTED_INVALID}@{LIFECYCLE_SCHEMA_VERSION}",
            None,
            disk_wrapper,
            wrapper,
        )

    def _maybe_offload(self, sc: SafeCanonical) -> tuple[Any, Any]:
        """Returns (disk_payload, memory_payload).  When the canonical payload fits under
        BLOB_THRESHOLD_BYTES both are sc.builtins.  When it exceeds the threshold the disk
        payload is a BlobRef stub ({"$blob":..,"bytes":n}) written write-ahead to the blob
        store, while the memory payload stays as sc.builtins so triggers, views, and routes
        always see the real fields (technical §3.7)."""
        if sc.nbytes <= BLOB_THRESHOLD_BYTES:
            return sc.builtins, sc.builtins
        blob_ref = self._record.put_blob(sc.raw_bytes)
        return {"$blob": blob_ref.sha256, "bytes": blob_ref.bytes}, sc.builtins

    def _producer_input(self, resolved: Any) -> tuple[dict[str, Any], str, Any]:
        """The recorded input fields, `input_sha256` and the Producer's input, from one byte string
        (K267). The input's canonical bytes are built once: recorded (inline or as a blob), hashed,
        and decoded into a fresh value for the Producer. The Producer runs with exactly what the
        record holds, as its own copy: a change it makes reaches no View, no staged event and no
        other Producer (F-PROD-3 as amended 2026-10-09, isolation by copy). A value with no
        canonical form raises InputTypeError, recorded by the caller as InputBuildFailed.

        A frozen Struct input decodes back into its own type; any other input arrives as the
        record's JSON shape (dicts, lists, scalars)."""
        if resolved is None:
            return {"resolved_input": None}, content_hash(None), None
        check_input(resolved)
        sc = try_canonical(resolved)
        if not sc.ok:
            raise InputTypeError(
                f"producer input has no canonical form: {sc.reason} at {sc.at_path}"
            )
        if sc.nbytes <= BLOB_THRESHOLD_BYTES:
            fields: dict[str, Any] = {"resolved_input": sc.builtins}
        else:
            blob_ref = self._record.put_blob(sc.raw_bytes)
            fields = {"input_blob": {"$blob": blob_ref.sha256, "bytes": blob_ref.bytes}}
        if isinstance(resolved, Struct):
            copy = msgspec.json.decode(sc.raw_bytes, type=type(resolved))
        else:
            copy = msgspec.json.decode(sc.raw_bytes)
        return fields, sc.hash, copy

    def _resolved_input_fields(self, resolved: Any) -> dict[str, Any]:
        """The TriggerFired input field(s): per D-5, EXACTLY ONE of `resolved_input`
        (inline, ≤ threshold) or `input_blob` (the BlobRef when oversized) is present; the
        hash is always recorded separately in input_sha256. None → an inline resolved_input
        of None. Raises (caught by the caller as InputBuildFailed) if non-canonical.

        The blob field is `input_blob` (carrying the BlobRef), NOT `$blob`: the locked v0.1
        schema named it `$blob`, but that produced the footgun `{"$blob": {"$blob": ...}}`
        (field key and BlobRef key collide). Renamed under P-TRIGGERFIRED-INPUT-BLOB
        (Architect-directed, carried ahead). The emission-payload blob case keeps the bare
        BlobRef shape — there the payload genuinely IS a BlobRef, so no collision."""
        if resolved is None:
            return {"resolved_input": None}
        sc = try_canonical(resolved)
        if not sc.ok:
            raise ValueError(f"resolved input not canonical: {sc.reason} at {sc.at_path}")
        if sc.nbytes <= BLOB_THRESHOLD_BYTES:
            return {"resolved_input": sc.builtins}
        blob_ref = self._record.put_blob(sc.raw_bytes)
        return {"input_blob": {"$blob": blob_ref.sha256, "bytes": blob_ref.bytes}}

    def _track_lifecycle(self, event: Event) -> None:
        if event.kind == PRODUCER_STARTED:
            self.started_total += 1
        elif event.kind in (
            PRODUCER_COMPLETED,
            PRODUCER_FAILED,
            PRODUCER_CANCELLED,
        ):
            self.ended_total += 1
            self.inflight = max(0, self.inflight - 1)

    def _view_failure(self, view_name: str, seq: int, exc: Exception) -> None:
        """A View raised in update() — fatal for the run (§6.3). Append the terminal
        RunFinalised{reason:view_failure} through the one append path (no further views/triggers
        run) and mark the run FAILED. Routes through `_append`, not `cycle`, because it must run
        inside step 3 after the cycle's accounting; it keeps its own run-field updates (the Event
        pointers, the count, the control-queue clear, the phase)."""
        rt = self._runtime
        payload = {
            "reason": RunFailureReason.VIEW_FAILURE,
            "view": view_name,
            "seq": seq,
            "error": describe_error(exc),
        }
        schema = f"{RUN_FINALISED}@{LIFECYCLE_SCHEMA_VERSION}"
        envelope = self._append(RUN_FINALISED, schema, None, payload)
        rt._final_event = Event(
            seq=envelope["seq"],
            kind=RUN_FINALISED,
            schema=schema,
            producer=None,
            t=envelope["t"],
            payload=payload,
        )
        rt._last_event = rt._final_event
        self.counts[RUN_FINALISED] = self.counts.get(RUN_FINALISED, 0) + 1
        self.control.clear()  # abandon any queued control events: nothing follows RunFinalised
        rt._phase = RunPhase.FAILED

    def _stage_routes(self, event: Event) -> None:
        routes = self._reg.routes
        for ordinal in self._route_index.select(event):
            r = routes[ordinal]
            try:
                message = r.transform(event)
            except Exception as exc:  # noqa: BLE001 — design §6.3: route transform raises -> InputBuildFailed
                self.control.append(
                    _Lifecycle(
                        INPUT_BUILD_FAILED,
                        {"route_id": r.id, "firing_key": None, "error": describe_error(exc)},
                    )
                )
                continue
            self.staged[r.slot] = message
            self.control.append(
                _Lifecycle(
                    INJECTION_APPLIED,
                    {
                        "route_id": r.id,
                        "target_input_slot": r.slot,
                        "message_sha256": content_hash(message),
                    },
                )
            )

    def _eval_triggers(self, event: Event, append_index: int) -> None:
        # ONE TriggerContext per appended event, shared by every Trigger's predicate +
        # input_builder (event/views/staged do not vary per Trigger) — allocates once per event.
        # views/staged are wrapped read-only (MappingProxyType): TriggerContext is public and
        # frozen, and a predicate/input_builder must not mutate the live run state — predicates in
        # particular now reach `staged` and are supposed to be pure reads (review #25). The proxy
        # is a view (no copy) and matches the documented `Mapping` type of the ctx fields.
        ctx = TriggerContext(
            event=event,
            views=MappingProxyType(self._reg.views),
            staged=MappingProxyType(self.staged),
        )
        triggers = self._reg.triggers
        for idx in self._trigger_index.select(event):
            if idx in self.quarantined:
                continue
            t = triggers[idx]
            # This append matches the trigger's subscription — count it for the logical
            # cooldown (kernel §6: cooldown is measured in subscription-matching appends).
            self.trigger_match_count[idx] = self.trigger_match_count.get(idx, 0) + 1
            t0 = time.perf_counter()
            try:
                fired = t.predicate(ctx)
            except Exception as exc:  # noqa: BLE001 — design §6.3: predicate raises -> immediate quarantine
                self._quarantine(idx, t.id, reason="exception", error=describe_error(exc))
                continue
            elapsed_us = (time.perf_counter() - t0) * 1e6
            if elapsed_us > self._budget_us:
                self.pred_violations[idx] = self.pred_violations.get(idx, 0) + 1
                if self._diag is not None:  # off-bus, post-decision; never on a disabled run
                    self._diag.budget_violation(
                        seq=event.seq,
                        predicate_id=t.id,
                        measured_us=elapsed_us,
                        count=self.pred_violations[idx],
                    )
                if self.pred_violations[idx] >= self._hysteresis_k:
                    self._quarantine(idx, t.id, reason="budget", measured_us=elapsed_us)
                    continue
            else:
                self.pred_violations[idx] = 0
            if not fired:
                if self._diag is not None:  # record the non-firing evaluation (§3.8)
                    self._diag.predicate_evaluated(
                        seq=event.seq, predicate_id=t.id, result=False, elapsed_us=elapsed_us
                    )
                continue
            # Trigger-level logical cooldown (kernel §6 / technical §10): suppress a firing
            # within `appends` subscription-matching cycles of this trigger's last firing.
            # CHECKED BEFORE policy.admit so a cooldown-suppressed cycle does NOT consume the
            # policy's firing state — e.g. PerKey.admit mutates its seen-set, and a later
            # cooldown `continue` would permanently consume a key that never fired (silent
            # data loss). Logical cooldowns are append-counted and fully replayable;
            # wall-clock cooldowns are handled at registration (replay-ceiling demotion) —
            # pending-timer enforcement is deferred (see BLACKBOARD ## Deferred).
            cd = t.cooldown
            if isinstance(cd, Logical) and cd.appends > 0:
                last = self.trigger_last_fired_match.get(idx)
                if last is not None and self.trigger_match_count[idx] - last < cd.appends:
                    continue
            # The firing-policy admit (PerKey canonical-encodes the key for dedup) can raise
            # on a non-canonical key; treat that as an input-build failure rather than
            # crashing the writer (technical §10, §6.3).
            try:
                do_fire, firing_key = t.policy.admit(
                    event, append_index, self.fired, self.seen, idx
                )
            except Exception as exc:  # noqa: BLE001 — user code (View, Route, Predicate, policy, input builder) raising is recorded per §6.3, never a writer crash
                self.control.append(
                    _Lifecycle(
                        INPUT_BUILD_FAILED,
                        {"trigger_id": t.id, "firing_key": None, "error": describe_error(exc)},
                    )
                )
                continue
            if not do_fire:
                continue
            # Build → canonicalize → copy the resolved input, ALL inside one guard: a
            # non-canonical builder output is an InputBuildFailed (no Producer starts), never
            # an uncaught crash (technical §6.2 step 5 / §6.3 / F-TRIG-5). K267: the recorded
            # input, its hash and the Producer's copy come from one canonical byte string.
            try:
                resolved = t.input_builder(ctx)
                input_fields, input_hash, producer_input = self._producer_input(resolved)
            except Exception as exc:  # noqa: BLE001 — user code (View, Route, Predicate, policy, input builder) raising is recorded per §6.3, never a writer crash
                self.control.append(
                    _Lifecycle(
                        INPUT_BUILD_FAILED,
                        {
                            "trigger_id": t.id,
                            "firing_key": firing_key,
                            "error": describe_error(exc),
                        },
                    )
                )
                continue
            instance = str(ULID())
            parent = event.producer.instance if event.producer else None
            self.control.append(
                _Lifecycle(
                    TRIGGER_FIRED,
                    {
                        "trigger_id": t.id,
                        "firing_key": firing_key,
                        "factory": t.starts,
                        "instance": instance,  # the spawned Producer instance — F-OBS-2
                        **input_fields,
                        "input_sha256": input_hash,
                    },
                )
            )
            self.scheduled.append((t.starts, producer_input, instance, parent))
            self.trigger_last_fired_match[idx] = self.trigger_match_count[idx]

    def _quarantine(
        self,
        idx: int,
        trigger_id: str,
        *,
        reason: str,
        measured_us: float = 0.0,
        error: str | None = None,
    ) -> None:
        self.quarantined.add(idx)
        self.pred_violations[idx] = 0
        payload: dict[str, Any] = {
            "predicate_id": trigger_id,
            "trigger_id": trigger_id,
            "reason": reason,
            "measured_us": measured_us,
            "k": self._hysteresis_k,
        }
        if error is not None:
            payload["error"] = error
        self.control.append(_Lifecycle(PREDICATE_QUARANTINED, payload))
