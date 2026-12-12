# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""R-2 — Pipeline with structured error cascade + halt-with-resume (product §8; §0.1), as a frozen
typed ``Topology`` declaration.

This is the integrated error-handling demonstration, run on a PERSISTENT bus so the halt-with-resume
crosses a process boundary. It exercises, on its OWN run record, every mechanism it names:

  1. ProducerEmittedInvalidEvent — the transform stage, on its FIRST attempt at the seeded fault
     row, emits an UNDECLARED event kind. The bus boundary rejects it: no fabricated Transformed
     reaches the log, a substrate.ProducerEmittedInvalidEvent is sequenced instead.
  2. Retry enriched via a Route — a Route subscribed to ProducerEmittedInvalidEvent stages the
     failure reason into a Slot; the retry Trigger's input reads that staged reason and re-fires the
     transform with attempt=2, which succeeds.
  3. RetryExhausted escalation — a per-row invalid-count View bounds retries. Past the cap, the
     retry Trigger stops and an escalation Trigger fires an escalator Producer that emits a
     RetryExhausted application event.
  4. input raise -> InputBuildFailed — a deliberately malformed row makes a guarded input mapping
     raise; the kernel records substrate.InputBuildFailed (no Producer starts) rather than crashing.
  5. pause_await_input -> resume — RetryExhausted trips a pause_await_input TerminationPolicy: the
     run PAUSES awaiting a human decision. A resume injects an OperatorOverride event that fires a
     recovery Producer and the run finalises. Because the bus is persistent, the pause survives a
     process restart.

Converted from the builder-function form at stage 5 of the substrate refactor. The events equal the
pre-conversion builder's under the Golden Master comparator with a derived-name map (only derived
names and ``fingerprint.qualname`` differ). No part is named by an author string: the Producers
derive their kinds from their bodies (``parse``, ``transform``, ``escalate``, ``recover``), the View
from its type (``invalid-by-row``), the Slot from its type (``failure-reason``), and the Triggers
and the Route as ``<what-it-starts-or-stages>-on-<event>``. The retry and escalate Triggers
subscribe to the reserved lifecycle kind ``substrate.ProducerEmittedInvalidEvent`` by naming its
``lifecycle.ProducerEmittedInvalidEvent`` Struct (declared ``external``), which the declaration
layer resolves through the Struct's ``wire_kind``.

CI mode uses deterministic stand-ins so the whole cascade is reproducible; the walkthrough swaps a
real local LLM into the transform stage.
"""

from __future__ import annotations

from collections.abc import AsyncIterator
from typing import Any

from msgspec import Struct

from substrate.kernel.kinds import PRODUCER_EMITTED_INVALID
from substrate.kernel.envelope import Subscription
from substrate.kernel.trigger import PerEvent
from substrate.termination import any_of, pause_await_input
from substrate.kernel.termination import quiescence
from ...agents.model_call import Responder, ModelRequest
from ...kernel.names import ViewName, kebab
from ...kernel.producer import Producer
from ...kernel.route import Route, Slot
from ...kernel.topology import Initial, Topology
from ...kernel.trigger import Trigger
from ...kernel.view import View
from ...kernel.lifecycle import ProducerEmittedInvalidEvent
from ...kernel.envelope import Event

# the per-row retry budget: attempts beyond this escalate to RetryExhausted instead of looping.
MAX_RETRIES = 1


class Row(Struct, frozen=True):
    row: int
    raw: str


class Transformed(Struct, frozen=True):
    row: int
    out: str
    attempt: int


class RetryExhausted(Struct, frozen=True):
    row: int
    reason: str
    attempts: int


class Recovered(Struct, frozen=True):
    row: int
    by: str


class OperatorOverride(Struct, frozen=True):
    """The external resume event a human supplies to a paused run (producer=null on the bus: it is
    externally injected, not Producer-emitted)."""

    row: int
    note: str


# A Producer-undeclared event kind: the transform stage yields THIS on the fault row's first
# attempt. The transform kind only declares Transformed, so emitting BadEmission is rejected at the
# bus boundary -> substrate.ProducerEmittedInvalidEvent (NOT a fabricated Transformed).
class BadEmission(Struct, frozen=True):
    row: int
    junk: str


class FailureReason(Struct, frozen=True):
    """The staged failure a Route carries forward (mechanism 2). The Slot derives its name
    ``failure-reason`` from this type; the retry and escalate input mappings read it from the
    slot."""

    reason: str
    raw: str
    row: int | None


class _InvalidByRow:
    """A custom View counting substrate.ProducerEmittedInvalidEvent per source row. The retry budget
    reads it; deterministic (a pure projection of the bus). The row is carried on the invalid
    event's raw_payload (the offending BadEmission's row field). The derived View name is
    ``invalid-by-row`` (its type)."""

    deterministic = True

    def __init__(self) -> None:
        self.subscription = Subscription(kinds=frozenset({PRODUCER_EMITTED_INVALID}))
        self._by_row: dict[int, int] = {}

    def update(self, event: Event) -> None:
        payload = event.payload if isinstance(event.payload, dict) else {}
        raw = payload.get("raw_payload")
        row = raw.get("row") if isinstance(raw, dict) else None
        if isinstance(row, int):
            self._by_row[row] = self._by_row.get(row, 0) + 1

    def value(self) -> dict[int, int]:
        return dict(self._by_row)


def _parser(rows: list[str], deterministic: bool) -> Producer[None, Row]:
    async def parse(_: None, /) -> AsyncIterator[Row]:
        for i, raw in enumerate(rows):
            yield Row(row=i, raw=raw)

    return Producer(parse, (Row,), deterministic=deterministic)


def _transformer(
    responder: Responder,
    fault_row: int | None,
    hard_fault_row: int | None,
    deterministic: bool,
) -> Producer[dict[str, Any], Transformed]:
    async def transform(inp: dict[str, Any], /) -> AsyncIterator[Any]:
        row = inp.get("row", 0)
        raw = inp.get("raw", "")
        attempt = int(inp.get("attempt", 1))
        # A RECOVERABLE fault: the FIRST attempt at fault_row emits an UNDECLARED kind (rejected at
        # the bus -> ProducerEmittedInvalidEvent); the retry-with-enrichment re-fire (attempt >= 2)
        # succeeds. Demonstrates retry SUCCESS.
        if row == fault_row and attempt == 1:
            yield BadEmission(row=row, junk="<<invalid>>")
            return
        # An UNRECOVERABLE fault: every attempt emits the undeclared kind, so the retry budget is
        # exhausted -> escalation. Demonstrates RetryExhausted.
        if row == hard_fault_row:
            yield BadEmission(row=row, junk="<<persistently-invalid>>")
            return
        yield Transformed(
            row=row,
            out=(await responder.respond(ModelRequest(prompt=raw))).text,
            attempt=attempt,
        )

    return Producer(transform, (Transformed,), deterministic=deterministic)


def _escalator(deterministic: bool) -> Producer[dict[str, Any], RetryExhausted]:
    async def escalate(inp: dict[str, Any], /) -> AsyncIterator[RetryExhausted]:
        yield RetryExhausted(
            row=int(inp.get("row", -1)),
            reason=str(inp.get("reason", "")),
            attempts=int(inp.get("attempts", 0)),
        )

    return Producer(escalate, (RetryExhausted,), deterministic=deterministic)


def _recoverer(deterministic: bool) -> Producer[dict[str, Any], Recovered]:
    async def recover(inp: dict[str, Any], /) -> AsyncIterator[Recovered]:
        yield Recovered(row=int(inp.get("row", -1)), by=str(inp.get("by", "operator")))

    return Producer(recover, (Recovered,), deterministic=deterministic)


def operator_override(row: int = 1) -> OperatorOverride:
    """The resume-event factory (``substrate resume --input r2_pipeline.py:operator_override``)."""
    return OperatorOverride(row=row, note="operator approved manual recovery")


def _under_cap(raw_payload: Any, invalid_by_row: dict[int, int]) -> bool:
    """True if the row of this invalid emission is still within the retry budget. Reads the per-row
    invalid count View; the Nth invalid (N <= MAX_RETRIES) retries, beyond escalates."""
    row = raw_payload.get("row") if isinstance(raw_payload, dict) else None
    if row is None:
        return False
    return int(invalid_by_row.get(row, 0)) <= MAX_RETRIES


def pipeline_topology(
    rows: list[str],
    *,
    transform_model: Responder,
    fault_row: int | None = 1,
    hard_fault_row: int | None = None,
    malformed_row: int | None = None,
    deterministic: bool = True,
) -> Topology:
    """Build the R-2 pipeline as a frozen declaration. ``rows`` are the input rows;
    ``transform_model`` is the Responder for the transform stage.

    ``fault_row`` (default 1) is a RECOVERABLE fault: its first transform attempt emits an
    undeclared kind (-> ProducerEmittedInvalidEvent), and the retry-with-enrichment re-fire succeeds
    (mechanisms 1, 2). ``hard_fault_row``, if set, is an UNRECOVERABLE fault: every attempt emits
    the undeclared kind, exhausting the retry budget -> RetryExhausted -> pause_await_input
    (mechanisms 3, 5). ``malformed_row``, if set, is a row whose to-transform input mapping raises
    (-> InputBuildFailed, mechanism 4). ``deterministic`` flags kinds for Level-3(a) replay (True in
    CI)."""
    parser = _parser(rows, deterministic)
    transform = _transformer(transform_model, fault_row, hard_fault_row, deterministic)
    escalator = _escalator(deterministic)
    recovery = _recoverer(deterministic)
    # the View name derives from its type: ``_InvalidByRow`` -> ``invalid-by-row``; ``make`` mints a
    # fresh projection per run so the declaration stays reusable across the pause/resume boundary.
    invalid_view = View(
        ViewName(kebab(_InvalidByRow.__name__.lstrip("_"))),
        _InvalidByRow,
        lambda v: v,
    )
    failure = Slot(FailureReason)

    def _to_transform_input(c: Any) -> dict[str, Any]:
        row = c.event.row
        # the deliberate input-mapping raise (mechanism 4): a malformed row makes the mapping raise
        # -> the kernel records InputBuildFailed (no transform starts).
        if malformed_row is not None and row == malformed_row:
            raise ValueError(f"malformed row {row}: cannot build transform input")
        return {"row": row, "raw": c.event.raw, "attempt": 1}

    def _retry_input(c: Any) -> dict[str, Any]:
        # mechanism 2: enrichment via a Route. The failure reason was staged into the failure Slot
        # by the failure-context Route from the SAME invalid event; the retry input carries it.
        staged = c[failure]
        row = c.event.raw_payload.get("row") if isinstance(c.event.raw_payload, dict) else None
        return {
            "row": row,
            "raw": staged.raw if staged is not None else "",
            "attempt": 2,
            "prior_reason": staged.reason if staged is not None else "",
        }

    def _escalate_input(c: Any) -> dict[str, Any]:
        staged = c[failure]
        row = c.event.raw_payload.get("row") if isinstance(c.event.raw_payload, dict) else None
        return {
            "row": row,
            "reason": staged.reason if staged is not None else "invalid emission",
            "attempts": MAX_RETRIES + 1,
        }

    def _failure_reason(e: ProducerEmittedInvalidEvent) -> FailureReason:
        raw = e.raw_payload if isinstance(e.raw_payload, dict) else {}
        return FailureReason(reason=str(e.reason), raw=raw.get("junk", ""), row=raw.get("row"))

    return Topology(
        producers=(parser, transform, escalator, recovery),
        views=(invalid_view,),
        routes=(
            # the failure-context Route (mechanism 2): stage the failure reason from the invalid
            # event into the failure Slot, so the retry/escalate inputs can enrich.
            Route(on=ProducerEmittedInvalidEvent, into=failure, transform=_failure_reason),
        ),
        triggers=(
            # parser -> transform (PerEvent: one transform per row). The to-transform input mapping
            # raises on a malformed row (mechanism 4).
            Trigger(
                on=Row,
                start=transform,
                input=_to_transform_input,
                policy=PerEvent(),
            ),
            # retry within budget (mechanism 2): on an invalid emission, if this row is still under
            # the retry cap, re-fire the transform (attempt=2) enriched with the staged reason.
            Trigger(
                on=ProducerEmittedInvalidEvent,
                start=transform,
                when=lambda c: _under_cap(c.event.raw_payload, c[invalid_view]),
                input=_retry_input,
                policy=PerEvent(),
            ),
            # escalate past budget (mechanism 3): once the cap is exceeded, fire the escalator,
            # which emits RetryExhausted.
            Trigger(
                on=ProducerEmittedInvalidEvent,
                start=escalator,
                when=lambda c: not _under_cap(c.event.raw_payload, c[invalid_view]),
                input=_escalate_input,
                policy=PerEvent(),
            ),
            # operator override resumes a paused run (mechanism 5): the external OperatorOverride
            # fires the recovery Producer.
            Trigger(
                on=OperatorOverride,
                start=recovery,
                input=lambda c: {"row": c.event.row, "by": "operator"},
                policy=PerEvent(),
            ),
        ),
        initial=(Initial(parser, None),),
        external=(ProducerEmittedInvalidEvent, OperatorOverride),
        # PAUSE on RetryExhausted (mechanism 5), UNLESS the operator has already overridden it (so
        # the resumed run drives to a terminal instead of re-pausing). Else, finalise on QUIESCENCE
        # (no work in flight). Quiescence — not all_completed — is the right terminal here because a
        # resume runs in a fresh process: the started/ended COUNTS carry the whole prior record, so
        # a completed>=started terminal could never be met across the pause boundary. ``running ==
        # 0`` is process-local and correct for both the initial pause and the resumed finalise.
        termination=any_of(
            pause_await_input(
                lambda c: c.counts("RetryExhausted") >= 1 and c.counts("OperatorOverride") == 0,
                resume_condition="OperatorOverride",
            ),
            quiescence(),
        ),
    )
