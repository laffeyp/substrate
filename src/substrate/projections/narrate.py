# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Narration — the legible prose projection of a run record (Wave 14).

A pure, deterministic projection from the immutable log to a human-readable account of
what happened (F-OBS-6: read-only, no bus emission, no record mutation). It is the data
layer a UI renders and the engine behind `substrate narrate`; it adds no state and no
events, and the same record always narrates identically — the wall-clock `t` and other
supplementary metadata never enter the prose (only kind, producer kind, and the salient
payload fields do).

Narration tells the STORY (the plot), not every heartbeat. By default it renders:
  - the substrate.* causal beats in prose — a TriggerFired as "starts <producer>", a
    TerminationMatched as "termination matched: <decision>", finalisation, and EVERY
    authoring failure (ProducerFailed / InputBuildFailed / PredicateQuarantined /
    ProducerEmittedInvalidEvent) — these are the load-bearing beats a reader must see;
  - every APPLICATION event (a non-substrate.* kind) as "<producer> -> <Kind> (<fields>)"
    — the actual work the topology did.
It SUPPRESSES the pure lifecycle bracketing (ProducerStarted / ProducerCompleted /
InjectionApplied) by default: the trigger beat already says a producer started and the
application event says what it did, so the brackets are noise for a human reader. Pass
`lifecycle=True` (the CLI `--lifecycle` flag) to include them and recover a complete,
every-frame account.

Like the inspect surface, every function accepts a `Record`, a record root path, OR an iterable
of envelope dicts (the surface `substrate-ui`, the CLI and the test helpers speak), and the
output cites sequence numbers — identification always happens by seq, never by prose
position.
"""

from __future__ import annotations

from collections.abc import Callable, Iterable, Iterator
from pathlib import Path
from typing import Any

from msgspec import Struct

from ..kernel.constants import (
    FAILURE_KINDS,
    INITIAL_TRIGGER_ID,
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
from ..kernel.policies import Decision
from ..lifecycle import (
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
from ..kernel.record.read_model import Record
from ..types import Event, ProducerRef

# Lifecycle bracketing suppressed by default — implied by the trigger beat + the work event.
_LIFECYCLE_NOISE = frozenset(
    {
        PRODUCER_STARTED,
        PRODUCER_COMPLETED,
        INJECTION_APPLIED,
    }
)

# Large / structural payload fields elided from the one-line field summary (they dominate the
# line and carry no story; the same elision the CLI's aligned `tail` view applies, plus the
# invalid-emission raw echo).
_ELIDE = frozenset({"topology", "schemas", "baseline", "config", "raw_payload", "producer"})

_FAILURE_KINDS = FAILURE_KINDS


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
