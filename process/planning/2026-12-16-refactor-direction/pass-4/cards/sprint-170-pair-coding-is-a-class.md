---
id: 170
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 170 — pair coding is a named Topology

## scope

The package `examples/pair_coding/` is created with `topology.py`, which holds the class `PairCoding`, its two events and its Producers' bodies. The driver's model now writes the code. Its templates come in card 171, and it first runs in card 172.

## prerequisites

- 004 (installs Jinja2 with `dev`)
- 006 (creates `examples/`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "The examples"
- `src/substrate/examples/pair_coding.py`, the old form
- `tests/topology/test_run.py`, the pattern of a named Topology

## signal contract

### Emits

- `CodeChunk` (file_path, text, chunk_index), `Suggestion` (file_path, anchor_seq, rationale), and `ModelUsage`, the library's, before each, when the class is run

### Consumes

- the files under `context_files`

### Invariants

- The old module is unchanged and works.
- The Triggers are still `to-navigator` and `next-chunk`.

## artifact contract

### Files created

- `examples/pair_coding/__init__.py`
- `examples/pair_coding/topology.py`

### Files modified

- none

### Edits

**`examples/pair_coding/__init__.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Pair coding: a driver writes a program in parts, and a navigator comments on each."""

from .topology import CodeChunk, PairCoding, Suggestion

__all__ = ["CodeChunk", "PairCoding", "Suggestion"]
```

**`examples/pair_coding/topology.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""A driver writes code in chunks, and waits for a navigator's suggestion before the next."""

from __future__ import annotations

from collections.abc import AsyncIterator, Callable
from enum import StrEnum

from jinja2 import Environment
from msgspec import Struct

from substrate import (
    Ctx,
    Initial,
    Predicate,
    Producer,
    Route,
    Slot,
    Topology,
    Trigger,
    kind_buffer,
)
from substrate.models.model_call import ModelRequest, ModelUsage, Responder

_RATIONALE_LENGTH = 120


class CodeChunk(Struct, frozen=True):
    file_path: str
    text: str
    chunk_index: int


class Suggestion(Struct, frozen=True):
    file_path: str
    anchor_seq: int
    rationale: str


class DriverTurn(Struct, frozen=True):
    written: tuple[CodeChunk, ...] = ()
    suggestion: Suggestion | None = None


class NavigatorTurn(Struct, frozen=True):
    chunk: CodeChunk
    anchor_seq: int


class _TriggerName(StrEnum):
    TO_NAVIGATOR = "to-navigator"
    NEXT_CHUNK = "next-chunk"


_CODE = kind_buffer(CodeChunk)
_SUGGESTION = Slot(of=Suggestion)


class PairCoding(Topology):
    def __init__(
        self,
        task: str,
        *,
        driver: Responder,
        navigator: Responder,
        prompts: Environment,
        chunks: int = 3,
        file_path: str = "solution.py",
        deterministic: bool = False,
    ) -> None:
        if chunks < 1:
            raise ValueError(f"chunks must be >= 1, got {chunks}")
        drive = Producer(
            _driver(driver, prompts, task, file_path),
            (CodeChunk, ModelUsage),
            deterministic=deterministic,
        )
        navigate = Producer(
            _navigator(navigator, prompts), (Suggestion, ModelUsage), deterministic=deterministic
        )
        super().__init__(
            producers=(drive, navigate),
            views=(_CODE,),
            triggers=(
                Trigger(
                    on=CodeChunk,
                    start=navigate,
                    input=_navigator_turn,
                    name=_TriggerName.TO_NAVIGATOR,
                ),
                Trigger(
                    on=Suggestion,
                    start=drive,
                    when=_has_chunks_left(chunks),
                    input=_driver_turn,
                    name=_TriggerName.NEXT_CHUNK,
                ),
            ),
            routes=(
                Route(on=Suggestion, into=_SUGGESTION, transform=lambda suggestion: suggestion),
            ),
            initial=(Initial(drive, DriverTurn()),),
        )


def _has_chunks_left(chunks: int) -> Predicate[Ctx[Suggestion]]:
    return Predicate(lambda context: len(context[_CODE]) < chunks)


def _navigator_turn(context: Ctx[CodeChunk]) -> NavigatorTurn:
    return NavigatorTurn(chunk=context.event, anchor_seq=context.seq)


def _driver_turn(context: Ctx[Suggestion]) -> DriverTurn:
    return DriverTurn(written=context[_CODE], suggestion=context[_SUGGESTION])


def _driver(
    responder: Responder, prompts: Environment, task: str, file_path: str
) -> Callable[[DriverTurn], AsyncIterator[ModelUsage | CodeChunk]]:

    async def drive(turn: DriverTurn) -> AsyncIterator[ModelUsage | CodeChunk]:
        prompt = prompts.get_template("drive.j2").render(
            task=task,
            file_path=file_path,
            chunks=[chunk.text for chunk in turn.written],
            suggestion=turn.suggestion.rationale if turn.suggestion else "",
        )
        reply = await responder.respond(ModelRequest(prompt=prompt))
        yield reply.usage
        yield CodeChunk(file_path=file_path, text=reply.text, chunk_index=len(turn.written))

    return drive


def _navigator(
    responder: Responder, prompts: Environment
) -> Callable[[NavigatorTurn], AsyncIterator[ModelUsage | Suggestion]]:

    async def navigate(turn: NavigatorTurn) -> AsyncIterator[ModelUsage | Suggestion]:
        prompt = prompts.get_template("navigate.j2").render(chunk=turn.chunk.text)
        reply = await responder.respond(ModelRequest(prompt=prompt))
        yield reply.usage
        yield Suggestion(
            file_path=turn.chunk.file_path,
            anchor_seq=turn.anchor_seq,
            rationale=reply.text[:_RATIONALE_LENGTH],
        )

    return navigate
```

### Content assertions

- `uv run --locked --extra dev --python 3.12 python -c "from examples.pair_coding import CodeChunk, PairCoding, Suggestion"`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check examples/pair_coding` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check examples/pair_coding` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001 examples/pair_coding` returns 0
- `uv run --locked --extra dev --python 3.12 mypy examples/pair_coding` returns 0

## observation contract

Cards 172, 173, 175 and 176 observe the class.

## rules

- 11: code nobody used is used or deleted, as the plan says for this pass; the notes name each piece.
- 12: `kind_buffer`, `Slot`, `Route`, `Predicate`, the default policies of Trigger and Topology.
- 16: an input is a Struct. The index of a chunk is the count of those before it.
- 18: prompts and models are handed in.
- 19: fewer than one chunk is refused before anything runs, because the run begins with one.

## done criteria

The class builds its parts from typed parameters, and what the driver's model answers is the code.

## notes

In the old module the driver asked its model, threw the answer away, and emitted the next of a list of chunks given beforehand. Its `task` was read by nothing. Both are now used: the driver's prompt holds the task, the code so far and the suggestion, and its answer is the chunk. `chunks` is the number of them.

What nothing read is deleted: the event `ChunkBoundary`, whose `kind` was always "function"; `Suggestion.suggested_text`, which was always null; and the code so far in the navigator's input.

Each body yields the usage of its model call, as `code_evolution` did already. It names the model, so the record says which model answered.

The Producers are now `drive` and `navigate`, the View `kind-buffer-code-chunk` and the Slot `suggestion`.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names the example's own events.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] Later cards hold the observation.
- [x] Two files, one concept.
