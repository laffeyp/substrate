# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Provenance queries: `explain_producer`, `trace_ancestry`, `view_at` and `decisions_between` — the
provenance-closure surface. All deterministic and read-only, returning typed structures that cite
sequence numbers."""

from __future__ import annotations

from collections.abc import Iterable
from pathlib import Path
from typing import Any

from ..kernel.envelope import Event
from ..kernel.errors import ProducerNotFound, SequenceOutOfRange
from ..kernel.log.read_model import Explanation, Record
from ..kernel.protocols import ViewShape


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


def view_at(
    record: Record | Path | str | Iterable[dict[str, Any]], seq: int, view: ViewShape
) -> Any:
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
    for envelope in Record.of(
        record
    ).events_raw():  # as written: a decision's payload stays its dict
        s = int(envelope.get("seq", -1))
        if a <= s <= b and str(envelope.get("kind", "")).startswith("substrate."):
            out.append(Event.from_envelope(envelope))
    return tuple(out)
