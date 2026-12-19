# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Queries a run record: a Producer's ancestry, a View at a seq, lifecycle events in a range."""

from __future__ import annotations

from collections.abc import Iterable
from pathlib import Path
from typing import Any

import msgspec

from ...bus.dispatch import Dispatch
from ...event import Event
from ...event.kinds import is_reserved
from ...exceptions import ProducerNotFoundError, SequenceOutOfRangeError
from ...view.standard import (
    BufferView,
    KindBuffer,
    KindCount,
    PerKindLatest,
    StartedCompletedCounts,
)
from ...view.view import View
from ..read_model import Explanation, Record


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
            raise ProducerNotFoundError(f"cycle detected in ancestry at instance={exp.instance!r}")
        seen.add(exp.instance)
        chain.append(exp)
        current = exp.parent
    return tuple(chain)


def view_at(
    record: Record | Path | str | Iterable[dict[str, Any]],
    seq: int,
    view: View[Any] | BufferView | KindBuffer | KindCount | PerKindLatest | StartedCompletedCounts,
) -> object:
    rec = Record.of(record)
    max_seq = max((int(e["seq"]) for e in rec.events_raw() if "seq" in e), default=-1)
    if seq < 0 or seq > max_seq:
        raise SequenceOutOfRangeError(
            f"seq {seq} is outside the record [0, {max_seq}] (view_at fidelity, §14)"
        )
    folded = view.for_new_run() if isinstance(view, View) else view
    dispatch = Dispatch((folded,), producers_of=lambda listener: listener.producers)
    for event in rec.events():
        if event.seq > seq:
            break
        if dispatch.parts_reached_by(event):
            folded.update(event)
    return folded.value()


def decisions_between(
    record: Record | Path | str | Iterable[dict[str, Any]], a: int, b: int
) -> tuple[Event, ...]:
    if a > b:
        raise SequenceOutOfRangeError(f"decisions_between: a={a} > b={b}")
    return tuple(
        msgspec.convert(frame, Event)
        for frame in Record.of(record).events_raw()
        if a <= frame["seq"] <= b and is_reserved(frame["kind"])
    )
