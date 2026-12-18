# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""How a run opens: the frames of a fresh run, and the state a resumed run restores."""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any

import msgspec
from ulid import ULID

from ..event import Event
from ..event.kinds import (
    PRODUCER_CANCELLED,
    PRODUCER_COMPLETED,
    PRODUCER_FAILED,
    PRODUCER_STARTED,
)
from ..event.lifecycle import (
    INITIAL_TRIGGER_ID,
    InputBuildFailed,
    LifecycleEvent,
    RunStarted,
    TriggerFired,
)
from ..record.read_model import Record
from ..topology.registration import InitialReg
from ..utils import describe_error
from ..view.definition import ViewShape
from .producer_input import producer_input

if TYPE_CHECKING:
    from ..record.record_writer import RecordWriter


@dataclass(frozen=True)
class OpeningFrame:
    event: LifecycleEvent
    scheduled: tuple[str, Any, str, str | None] | None = None


@dataclass(frozen=True)
class RestoredRun:
    next_seq: int
    counts: dict[str, int]
    started_total: int
    ended_total: int
    run_id: str | None
    name: str | None
    finalised: bool


def opening_frames(
    record: RecordWriter,
    opening: RunStarted,
    initials: list[InitialReg],
) -> Iterator[OpeningFrame]:
    yield OpeningFrame(opening)
    for init in initials:
        try:
            started_with = producer_input(record, init.input)
        except Exception as exc:  # noqa: BLE001 — the writer boundary: a failure in user code or the record is recorded, never a crash
            failed = InputBuildFailed(
                trigger_id=INITIAL_TRIGGER_ID,
                firing_key=INITIAL_TRIGGER_ID,
                error=describe_error(exc),
            )
            yield OpeningFrame(failed)
            continue
        fired = TriggerFired(
            trigger_id=INITIAL_TRIGGER_ID,
            firing_key=INITIAL_TRIGGER_ID,
            factory=init.kind,
            instance=str(ULID()),
            input_sha256=started_with.sha256,
            resolved_input=started_with.resolved_input,
            input_blob=started_with.input_blob,
        )
        yield OpeningFrame(fired, scheduled=(init.kind, started_with.copy, fired.instance, None))


def restore_run(envelopes: list[dict[str, Any]]) -> RestoredRun:
    runs = Record.of(envelopes).runs()
    latest = runs[-1] if runs else None
    counts: dict[str, int] = {}
    started_total = 0
    ended_total = 0
    for env in latest.frames if latest else ():
        kind = str(env.get("kind", ""))
        counts[kind] = counts.get(kind, 0) + 1
        if kind == PRODUCER_STARTED:
            started_total += 1
        elif kind in (PRODUCER_COMPLETED, PRODUCER_FAILED, PRODUCER_CANCELLED):
            ended_total += 1
    opening = latest.frames[0]["payload"] if latest and latest.run_id is not None else {}
    name = opening.get("name")
    return RestoredRun(
        next_seq=max((int(env.get("seq", -1)) for env in envelopes), default=-1) + 1,
        counts=counts,
        started_total=started_total,
        ended_total=ended_total,
        run_id=latest.run_id if latest else None,
        name=name if isinstance(name, str) else None,
        finalised=latest.finalised if latest else False,
    )


def fold_views(frames: list[dict[str, Any]], views: dict[str, ViewShape]) -> None:
    for frame in frames:
        event = msgspec.convert(frame, Event)
        for view in views.values():
            if view.subscription.matches(event):
                view.update(event)
