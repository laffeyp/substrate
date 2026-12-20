# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""A Topology that transforms rows, retries a refused answer, and pauses for an operator."""

from __future__ import annotations

from collections import Counter
from collections.abc import AsyncIterator, Sequence

from msgspec import Struct, convert

from substrate import (
    Ctx,
    Event,
    Initial,
    Predicate,
    Producer,
    Route,
    Slot,
    Topology,
    Trigger,
    View,
    ViewName,
    any_of,
    input_producer,
    kind_buffer,
    pause_await_input,
    quiescence,
)
from substrate.event.lifecycle import ProducerEmittedInvalidEvent
from substrate.models.model_call import ModelRequest, ModelUsage, Responder
from substrate.termination.policy import TermContext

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


class OperatorOverride(Struct, frozen=True):
    row: int
    note: str


class Recovered(Struct, frozen=True):
    row: int
    by: str


class BadEmission(Struct, frozen=True):
    row: int
    junk: str


class Faults(Struct, frozen=True):
    once: int | None = None
    always: int | None = None
    malformed: int | None = None

    def refuses(self, given: Transform) -> bool:
        return given.row == self.always or (given.row == self.once and given.attempt == 1)


class Parse(Struct, frozen=True):
    rows: tuple[str, ...]


class Transform(Struct, frozen=True):
    row: int
    raw: str
    attempt: int
    prior_reason: str = ""


class FailureReason(Struct, frozen=True):
    reason: str


class RefusedRow(Struct, frozen=True):
    row: int


async def parse(given: Parse, /) -> AsyncIterator[Row]:
    for number, raw in enumerate(given.rows):
        yield Row(row=number, raw=raw)


async def escalate(exhausted: RetryExhausted, /) -> AsyncIterator[RetryExhausted]:
    yield exhausted


async def recover(override: OperatorOverride, /) -> AsyncIterator[Recovered]:
    yield Recovered(row=override.row, by="operator")


def _transformer(
    responder: Responder, faults: Faults, *, deterministic: bool
) -> Producer[Transform, Transformed | ModelUsage | BadEmission]:
    async def transform(
        given: Transform, /
    ) -> AsyncIterator[Transformed | ModelUsage | BadEmission]:
        if faults.refuses(given):
            yield BadEmission(row=given.row, junk="<<invalid>>")
            return
        reply = await responder.respond(ModelRequest(prompt=given.raw))
        yield reply.usage
        yield Transformed(row=given.row, out=reply.text, attempt=given.attempt)

    return Producer(transform, (Transformed, ModelUsage), deterministic=deterministic)


def _refused_row(invalid: ProducerEmittedInvalidEvent) -> int:
    return convert(invalid.raw_payload, RefusedRow).row


def _count_refusal(refusals: Counter[int], event: Event) -> Counter[int]:
    refusals[_refused_row(convert(event.payload, ProducerEmittedInvalidEvent))] += 1
    return refusals


OPERATOR = input_producer(OperatorOverride)
PARSER = Producer(parse, (Row,), deterministic=True)
ESCALATOR = Producer(escalate, (RetryExhausted,), deterministic=True)
RECOVERER = Producer(recover, (Recovered,), deterministic=True)

ROWS = kind_buffer(Row)
REFUSALS: View[Counter[int]] = View(
    ViewName("refusals-by-row"),
    Counter,
    Counter,
    on=ProducerEmittedInvalidEvent,
    fold=_count_refusal,
)
FAILURE = Slot(FailureReason)


def may_retry(context: Ctx[ProducerEmittedInvalidEvent]) -> bool:
    return context[REFUSALS][_refused_row(context.event)] <= MAX_RETRIES


MAY_RETRY = Predicate(may_retry)


def _staged_reason(context: Ctx[ProducerEmittedInvalidEvent]) -> str:
    failure = context[FAILURE]
    return "" if failure is None else failure.reason


def _next_attempt(context: Ctx[ProducerEmittedInvalidEvent]) -> Transform:
    number = _refused_row(context.event)
    raw_by_row = {row.row: row.raw for row in context[ROWS]}
    return Transform(
        row=number,
        raw=raw_by_row[number],
        attempt=context[REFUSALS][number] + 1,
        prior_reason=_staged_reason(context),
    )


def _exhausted(context: Ctx[ProducerEmittedInvalidEvent]) -> RetryExhausted:
    number = _refused_row(context.event)
    return RetryExhausted(
        row=number, reason=_staged_reason(context), attempts=context[REFUSALS][number]
    )


def _waits_for_the_operator(context: TermContext) -> bool:
    return (
        context.quiescent
        and context.counts("RetryExhausted") > 0
        and context.counts("OperatorOverride") == 0
    )


class Pipeline(Topology):
    def __init__(
        self,
        rows: Sequence[str],
        *,
        transformer: Responder,
        faults: Faults = Faults(),
        deterministic: bool = False,
    ) -> None:
        transforming = _transformer(transformer, faults, deterministic=deterministic)

        def first_attempt(context: Ctx[Row]) -> Transform:
            row = context.event
            if row.row == faults.malformed:
                raise ValueError(f"malformed row {row.row}: cannot build transform input")
            return Transform(row=row.row, raw=row.raw, attempt=1)

        super().__init__(
            producers=(PARSER, transforming, ESCALATOR, RECOVERER, OPERATOR),
            views=(ROWS, REFUSALS),
            routes=(
                Route(
                    on=ProducerEmittedInvalidEvent,
                    into=FAILURE,
                    transform=lambda invalid: FailureReason(reason=invalid.reason.value),
                ),
            ),
            triggers=(
                Trigger(on=Row, start=transforming, input=first_attempt),
                Trigger(
                    on=ProducerEmittedInvalidEvent,
                    start=transforming,
                    when=MAY_RETRY,
                    input=_next_attempt,
                ),
                Trigger(
                    on=ProducerEmittedInvalidEvent,
                    start=ESCALATOR,
                    when=~MAY_RETRY,
                    input=_exhausted,
                ),
                Trigger(on=OperatorOverride, start=RECOVERER, input=lambda context: context.event),
            ),
            initial=(Initial(PARSER, Parse(rows=tuple(rows))),),
            termination=any_of(
                pause_await_input(_waits_for_the_operator, "OperatorOverride"), quiescence()
            ),
        )
