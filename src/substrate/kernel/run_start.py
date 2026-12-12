# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""How a run opens: the frames a fresh run starts with, and the state a resumed run restores
from its record."""

from __future__ import annotations

from collections.abc import Iterator
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any

from ulid import ULID

from .constants import INITIAL_TRIGGER_ID
from .envelope import Event
from .errors import describe_error
from .kinds import (
    INPUT_BUILD_FAILED,
    PRODUCER_CANCELLED,
    PRODUCER_COMPLETED,
    PRODUCER_FAILED,
    PRODUCER_STARTED,
    RUN_STARTED,
    TRIGGER_FIRED,
)
from .producer_input import producer_input
from .protocols import ViewShape
from .registration import InitialReg

if TYPE_CHECKING:
    from .log.record_writer import RecordWriter


@dataclass(frozen=True)
class OpeningFrame:
    kind: str
    payload: dict[str, Any]
    scheduled: tuple[str, Any, str, str | None] | None = None


@dataclass(frozen=True)
class RestoredRun:
    next_seq: int
    counts: dict[str, int]
    started_total: int
    ended_total: int
    run_id: str | None


def opening_frames(
    record: RecordWriter,
    manifest: dict[str, Any],
    initials: list[InitialReg],
) -> Iterator[OpeningFrame]:
    yield OpeningFrame(RUN_STARTED, manifest)  # seq 0
    for init in initials:
        instance = str(ULID())
        # Guard initial-input canonicalization: a non-canonical initial input becomes a
        # recorded InputBuildFailed (no Producer starts) rather than crashing the writer at
        # startup. K267: the recorded input, its hash and the Producer's copy come from one
        # canonical byte string.
        try:
            input_fields, input_hash, input_copy = producer_input(record, init.input)
        except Exception as exc:  # noqa: BLE001 — the writer boundary: a failure in user code or the record is recorded, never a crash
            yield OpeningFrame(
                INPUT_BUILD_FAILED,
                {
                    "trigger_id": INITIAL_TRIGGER_ID,
                    "firing_key": INITIAL_TRIGGER_ID,
                    "error": describe_error(exc),
                },
            )
            continue
        yield OpeningFrame(
            TRIGGER_FIRED,
            {
                "trigger_id": INITIAL_TRIGGER_ID,
                "firing_key": INITIAL_TRIGGER_ID,
                "factory": init.kind,
                "instance": instance,
                **input_fields,
                "input_sha256": input_hash,
            },
            scheduled=(init.kind, input_copy, instance, None),
        )


def restore_run(envelopes: list[dict[str, Any]]) -> RestoredRun:
    # 1) Restore from the log tail: next_seq (seq continuity), the registered Views (folded
    #    Level-1 over the existing record so the resume Trigger's predicate/input_builder
    #    see correct as-of state), and the kind counts + started/ended totals the
    #    TerminationPolicy reads. The counts and seq counter live on the Bus; the run_id on
    #    the Runtime. Views are deterministic Level-1 projections (kernel §4).
    max_seq = -1
    counts: dict[str, int] = {}
    started_total = 0
    ended_total = 0
    run_id: str | None = None
    for env in envelopes:
        seq = int(env.get("seq", -1))
        max_seq = max(max_seq, seq)
        kind = str(env.get("kind", ""))
        if kind == RUN_STARTED:
            # restore the ORIGINAL run_id so the resumed manifest/RunResult keep the run's
            # identity (the freshly-minted run_id established in _drive is discarded).
            rid = env.get("payload", {})
            if isinstance(rid, dict) and isinstance(rid.get("run_id"), str):
                run_id = rid["run_id"]
        counts[kind] = counts.get(kind, 0) + 1
        if kind == PRODUCER_STARTED:
            started_total += 1
        elif kind in (
            PRODUCER_COMPLETED,
            PRODUCER_FAILED,
            PRODUCER_CANCELLED,
        ):
            ended_total += 1
    return RestoredRun(
        next_seq=max_seq + 1,  # resumed appends continue the SAME seq sequence
        counts=counts,
        started_total=started_total,
        ended_total=ended_total,
        run_id=run_id,
    )


def fold_views(envelopes: list[dict[str, Any]], views: dict[str, ViewShape]) -> None:
    # Views fold the payload, not its Claim Check (resolved by recover_and_read).
    for env in envelopes:
        for view in views.values():
            event = Event.from_envelope(env)
            if view.subscription.matches(event):
                view.update(event)
