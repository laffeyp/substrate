# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tells what a pipeline's record holds: each row's fate, the pause and the recovery."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

from example_topologies.recorded_events import recorded
from substrate import read_record
from substrate.event.lifecycle import (
    InputBuildFailed,
    ProducerEmittedInvalidEvent,
    RunStarted,
    TerminationMatched,
)

from .topology import Recovered, RetryExhausted, Transformed


def report(record: Path) -> Iterator[str]:
    for row in recorded(record, Transformed):
        yield f"row {row.row} became {row.out!r} on attempt {row.attempt}"
    for invalid in recorded(record, ProducerEmittedInvalidEvent):
        yield f"an answer was refused ({invalid.reason}): {invalid.raw_payload}"
    for failure in recorded(record, InputBuildFailed):
        yield f"{failure.trigger_id} could not build its input: {failure.error}"
    for exhausted in recorded(record, RetryExhausted):
        yield f"row {exhausted.row} was given up after {exhausted.attempts} attempts"
    for termination in recorded(record, TerminationMatched):
        yield f"{termination.decision}, resumed by {termination.resume_condition or 'nothing'}"
    for recovered in recorded(record, Recovered):
        yield f"row {recovered.row} was recovered by the {recovered.by}"
    yield _continuity(record)


def _continuity(record: Path) -> str:
    positions = [frame["seq"] for frame in read_record(record)]
    is_unbroken = positions == list(range(len(positions)))
    runs = len(recorded(record, RunStarted))
    return f"{len(positions)} events of {runs} run, numbered without a gap: {is_unbroken}"
