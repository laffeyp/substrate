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
    return Record.of(record).explain(producer)


def trace_ancestry(
    record: Record | Path | str | Iterable[dict[str, Any]], producer: str
) -> tuple[Explanation, ...]:
    rec = Record.of(record)
    chain: list[Explanation] = []
    seen: set[str] = set()
    current: str | None = producer
    while current is not None:
        exp = rec.explain(current)
        if exp.instance in seen:
            raise ProducerNotFound(f"cycle detected in ancestry at instance={exp.instance!r}")
        seen.add(exp.instance)
        chain.append(exp)
        current = exp.parent
    return tuple(chain)


def view_at(
    record: Record | Path | str | Iterable[dict[str, Any]], seq: int, view: ViewShape
) -> Any:
    rec = Record.of(record)
    max_seq = max((int(e["seq"]) for e in rec.events_raw() if "seq" in e), default=-1)
    if seq < 0 or seq > max_seq:
        raise SequenceOutOfRange(
            f"seq {seq} is outside the record [0, {max_seq}] (view_at fidelity, §14)"
        )
    sub = view.subscription
    for event in rec.events():
        if event.seq > seq:
            break
        if sub.matches(event):
            view.update(event)
    return view.value()


def decisions_between(
    record: Record | Path | str | Iterable[dict[str, Any]], a: int, b: int
) -> tuple[Any, ...]:
    if a > b:
        raise SequenceOutOfRange(f"decisions_between: a={a} > b={b}")
    out: list[Any] = []
    for envelope in Record.of(record).events_raw():
        s = int(envelope.get("seq", -1))
        if a <= s <= b and str(envelope.get("kind", "")).startswith("substrate."):
            out.append(Event.from_envelope(envelope))
    return tuple(out)
