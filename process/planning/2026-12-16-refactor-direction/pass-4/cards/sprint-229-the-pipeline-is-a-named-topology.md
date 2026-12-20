---
id: 229
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 229 — the pipeline is a named Topology

## scope

`examples/pipeline/topology.py` is created with `class Pipeline(Topology)`: each row is transformed, a refused answer is tried once more and then escalated, and the run pauses for an operator. The operator's event comes from an input Producer. Two faults of the old form are mended: a retry gets the row's own text, and the pause waits for the rows still at work.

## prerequisites

- 006 (creates the package `examples`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "The examples"
- `process/planning/2026-12-16-refactor-direction/pass-4/CHUNKS.md`, "What holds in every group"
- `src/substrate/examples/spec_references/pipeline.py`
- `src/substrate/producer/input_producer.py`
- `src/substrate/termination/policy.py`, `TermContext`
- `src/substrate/view/standard.py`, `started_completed_counts`, a View that folds into a `Counter`

## signal contract

### Emits

- no tag of the vocabulary; the Topology's own events are `Row`, `Transformed`, `RetryExhausted`, `OperatorOverride` and `Recovered`, with the fields they have today, and `ModelUsage`, what each answer cost
- `substrate.ProducerEmittedInvalidEvent`, `substrate.InjectionApplied`, `substrate.InputBuildFailed` and `substrate.TerminationMatched`, emitted by the library when a row is faulty

### Consumes

- the files under `context_files`

### Invariants

- A row is tried at most `MAX_RETRIES + 1` times.
- `BadEmission` is declared by no Producer, so it never reaches the record as an event.

## artifact contract

### Files created

- `examples/pipeline/__init__.py`
- `examples/pipeline/topology.py`

### Files modified

- none

### Edits

**`examples/pipeline/__init__.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The pipeline example: rows are transformed, retried, escalated, and one waits for a person."""

from .topology import (
    OPERATOR,
    Faults,
    OperatorOverride,
    Pipeline,
    Recovered,
    RetryExhausted,
    Row,
    Transformed,
)

__all__ = [
    "OPERATOR",
    "Faults",
    "OperatorOverride",
    "Pipeline",
    "Recovered",
    "RetryExhausted",
    "Row",
    "Transformed",
]
```

**`examples/pipeline/topology.py`**, the whole new file:

```python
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
```

### Content assertions

- `uv run --locked --extra dev --python 3.12 python -c "from examples.pipeline import OPERATOR, Faults, Pipeline"`
- `sh -c '! grep -nE "dataclass|\bAny\b|external=|\.get\(" examples/pipeline/topology.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check examples/pipeline` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check examples/pipeline` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001 examples/pipeline` returns 0
- `uv run --locked --extra dev --python 3.12 mypy examples/pipeline` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py` returns 0

## observation contract

Card 231 observes the Topology, with a test for each of the two mended faults.

## rules

- 12: `input_producer` takes the place of `external=`, `kind_buffer` keeps the rows, and `Counter` counts the refusals.
- 14: each input is built by a function named for it.
- 16: every input is a frozen Struct; the three faulty rows are one value; the number of attempts is read from the count of refusals and not written beside it.
- 18: the Responder is handed in.
- 19: a malformed row raises where its input is built, and the library records it.

## done criteria

`Pipeline(...)` builds, and no Producer reads a dict.

## notes

The two faults, each seen by running the old form:

- The retry was given the refused junk as the row's text. Row 1, "beta", was asked of the model as `<<invalid>>`, so its recorded answer was an answer to another question. `_next_attempt` reads the row's text from the View of the rows.
- The run paused at the first `RetryExhausted` and cancelled what was still running. With a Responder that takes 0.2 seconds no row at all was transformed. The rule now asks for `context.quiescent`, so the pause comes when only the operator can go on.

`reason` reaches the retry through the Route, as the product spec asks of this topology. It is in the retry's recorded input.

`ModelUsage` puts on the record which model gave each answer; the live test of card 233 reads it.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation is in card 231.
- [x] Two files, one concept.
