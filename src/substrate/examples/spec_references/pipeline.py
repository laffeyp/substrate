# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Reference topology for a pipeline that retries bad output, escalates and pauses for input."""

from __future__ import annotations

from collections.abc import AsyncIterator
from typing import Any

from msgspec import Struct

from substrate.event.kinds import PRODUCER_EMITTED_INVALID
from substrate.event import Subscription
from substrate.trigger import PerEvent
from substrate.termination.recipes import any_of, pause_await_input
from substrate.termination.policy import quiescence
from substrate.models.model_call import Responder, ModelRequest
from substrate.producer.definition import Producer
from substrate.route import Route, Slot
from substrate.topology.definition import Initial, Topology
from substrate.trigger import Trigger
from substrate.utils import kebab
from substrate.view.definition import View, ViewName
from substrate.runtime.lifecycle_events import ProducerEmittedInvalidEvent
from substrate.event import Event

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
