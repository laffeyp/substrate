# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tells what an ensemble's record holds: the answers, the verdict and the members cancelled."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

from example_topologies.recorded_events import recorded
from substrate.event.lifecycle import ProducerCancelled

from .topology import Candidate, Verdict


def report(record: Path) -> Iterator[str]:
    candidates = recorded(record, Candidate)
    for candidate in candidates:
        yield f"{candidate.member} answered {candidate.answer!r}"
    for verdict in recorded(record, Verdict):
        yield f"the verdict is {verdict.chosen}: {verdict.answer!r}"
    for cancelled in recorded(record, ProducerCancelled):
        yield f"{cancelled.producer.kind} was cancelled"
    distinct = {candidate.answer.lower() for candidate in candidates}
    yield f"{len(distinct)} distinct answers among {len(candidates)}"
