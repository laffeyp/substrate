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
from substrate.agents.model_call import Responder, ModelRequest
from substrate.kernel.names import ViewName, kebab
from substrate.kernel.producer import Producer
from substrate.kernel.route import Route, Slot
from substrate.kernel.topology import Initial, Topology
from substrate.kernel.trigger import Trigger
from substrate.kernel.view import View
from substrate.kernel.lifecycle import ProducerEmittedInvalidEvent
from substrate.kernel.envelope import Event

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
    row: int
    note: str


class BadEmission(Struct, frozen=True):
    row: int
    junk: str


class FailureReason(Struct, frozen=True):
    reason: str
    raw: str
    row: int | None


class _InvalidByRow:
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
        if row == fault_row and attempt == 1:
            yield BadEmission(row=row, junk="<<invalid>>")
            return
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
    return OperatorOverride(row=row, note="operator approved manual recovery")


def _under_cap(raw_payload: Any, invalid_by_row: dict[int, int]) -> bool:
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
    parser = _parser(rows, deterministic)
    transform = _transformer(transform_model, fault_row, hard_fault_row, deterministic)
    escalator = _escalator(deterministic)
    recovery = _recoverer(deterministic)
    invalid_view = View(
        ViewName(kebab(_InvalidByRow.__name__.lstrip("_"))),
        _InvalidByRow,
        lambda v: v,
    )
    failure = Slot(FailureReason)

    def _to_transform_input(c: Any) -> dict[str, Any]:
        row = c.event.row
        if malformed_row is not None and row == malformed_row:
            raise ValueError(f"malformed row {row}: cannot build transform input")
        return {"row": row, "raw": c.event.raw, "attempt": 1}

    def _retry_input(c: Any) -> dict[str, Any]:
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
        routes=(Route(on=ProducerEmittedInvalidEvent, into=failure, transform=_failure_reason),),
        triggers=(
            Trigger(
                on=Row,
                start=transform,
                input=_to_transform_input,
                policy=PerEvent(),
            ),
            Trigger(
                on=ProducerEmittedInvalidEvent,
                start=transform,
                when=lambda c: _under_cap(c.event.raw_payload, c[invalid_view]),
                input=_retry_input,
                policy=PerEvent(),
            ),
            Trigger(
                on=ProducerEmittedInvalidEvent,
                start=escalator,
                when=lambda c: not _under_cap(c.event.raw_payload, c[invalid_view]),
                input=_escalate_input,
                policy=PerEvent(),
            ),
            Trigger(
                on=OperatorOverride,
                start=recovery,
                input=lambda c: {"row": c.event.row, "by": "operator"},
                policy=PerEvent(),
            ),
        ),
        initial=(Initial(parser, None),),
        external=(ProducerEmittedInvalidEvent, OperatorOverride),
        termination=any_of(
            pause_await_input(
                lambda c: c.counts("RetryExhausted") >= 1 and c.counts("OperatorOverride") == 0,
                resume_condition="OperatorOverride",
            ),
            quiescence(),
        ),
    )
