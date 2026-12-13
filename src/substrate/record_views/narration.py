# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Narration: `narrate` and `narration_summary` render a run's causal beats as prose — one line per
substrate.* beat plus every application event. Suppresses lifecycle bracketing by default
(`lifecycle=True` recovers every frame)."""

from __future__ import annotations

from collections.abc import Callable, Iterable, Iterator
from pathlib import Path
from typing import Any

from msgspec import Struct

from ..kernel.constants import INITIAL_TRIGGER_ID
from ..kernel.kinds import (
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
)
from ..kernel.lifecycle import (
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
from ..kernel.envelope import Event, ProducerRef
from ..kernel.log.read_model import Record
from ..kernel.termination import Decision


_LIFECYCLE_NOISE = frozenset(
    {
        PRODUCER_STARTED,
        PRODUCER_COMPLETED,
        INJECTION_APPLIED,
    }
)

_ELIDE = frozenset({"topology", "schemas", "baseline", "config", "raw_payload", "producer"})


class NarrationLine(Struct, frozen=True):
    seq: int
    kind: str
    text: str


class NarrationSummary(Struct, frozen=True):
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
    if isinstance(value, (list, tuple)):
        return repr(list(value)) if len(value) <= 4 else f"[{len(value)} items]"
    text = value if isinstance(value, str) else str(value)
    text = text.replace("\n", "\\n").replace("\r", "\\r").replace("\t", "\\t")
    return text if len(text) <= limit else text[: limit - 3] + "..."


def _producer_kind(reference: ProducerRef | None) -> str:
    return "?" if reference is None else reference.kind


def _fields(payload: Any, *, drop: frozenset[str] = frozenset()) -> str:
    if not isinstance(payload, dict):
        return ""
    bits = [f"{k}={_short(v)}" for k, v in payload.items() if k not in _ELIDE and k not in drop]
    return ", ".join(bits)


def _run_started(p: RunStarted) -> str:
    if not p.run_id:
        return "Run started."
    after = f", after run {p.previous_run_id}" if p.previous_run_id else ""
    return f"Run started (run_id={p.run_id}{after})."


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
        fields = _fields(event.payload)
        short = event.kind.removeprefix("substrate.")
        return f"{short} ({fields})" if fields else short
    fields = _fields(event.payload)
    head = f"{_producer_kind(event.producer)} -> {event.kind}"
    return f"{head} ({fields})" if fields else head


def narrate(
    record: Record | Path | str | Iterable[dict[str, Any]], *, lifecycle: bool = False
) -> Iterator[NarrationLine]:
    for event in Record.of(record).events():
        if not lifecycle and event.kind in _LIFECYCLE_NOISE:
            continue
        yield NarrationLine(seq=event.seq, kind=event.kind, text=_render(event))


def narration_summary(record: Record | Path | str | Iterable[dict[str, Any]]) -> NarrationSummary:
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
        elif kind == RUN_STARTED:
            finalised = False
            final_reason = None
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
