---
id: 235
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 235 — code is checked while it is written

## scope

`examples/code_synthesis/writing.py` is created with `class CheckedWriting(Topology)`, the Topology that code synthesis runs inside a Producer: a writer streams code in chunks, each declaration is checked as soon as it is whole, and the artifact is ready when all are valid. `examples/code_synthesis/__init__.py` names its events. Three faults of the old form are mended.

## prerequisites

- 234 (creates the template `write.j2`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "The examples"
- `process/planning/2026-12-16-refactor-direction/pass-4/CHUNKS.md`, "What holds in every group"
- `src/substrate/examples/spec_references/codesynth.py`
- `src/substrate/view/view.py`
- `src/substrate/view/standard.py`

## signal contract

### Emits

- no tag of the vocabulary; the Topology's own events are `CodeChunk`, which gains `is_last`, `Declaration`, `DeclarationChecked`, which takes the place of `TypecheckOk`, and `ArtifactReady`

### Consumes

- the files under `context_files`

### Invariants

- Each declaration is announced once, whole.
- The module reads no file and chooses no model.

## artifact contract

### Files created

- `examples/code_synthesis/__init__.py`
- `examples/code_synthesis/writing.py`

### Files modified

- none

### Edits

**`examples/code_synthesis/__init__.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The code synthesis example: code is checked while it is written, in a run of its own."""

from .writing import ArtifactReady, CheckedWriting, CodeChunk, Declaration, DeclarationChecked

__all__ = [
    "ArtifactReady",
    "CheckedWriting",
    "CodeChunk",
    "Declaration",
    "DeclarationChecked",
]
```

**`examples/code_synthesis/writing.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""A Topology that writes code in chunks and checks each declaration as soon as it is whole."""

from __future__ import annotations

import ast
import asyncio
import re
from collections.abc import AsyncIterator

from jinja2 import Environment
from msgspec import Struct, convert

from substrate import (
    Ctx,
    Event,
    Initial,
    Once,
    Predicate,
    Producer,
    Topology,
    Trigger,
    View,
    ViewName,
    kind_buffer,
)
from substrate.models.model_call import ModelRequest, Responder

CHUNK_CHARS = 30

_DECLARATION = re.compile(r"^(?:async )?def .*(?:\n(?:[ \t].*)?)*", re.MULTILINE)


class CodeChunk(Struct, frozen=True):
    text: str
    is_last: bool


class Declaration(Struct, frozen=True):
    index: int
    source: str


class DeclarationChecked(Struct, frozen=True):
    index: int
    is_valid: bool


class ArtifactReady(Struct, frozen=True):
    declarations: int


class Announce(Struct, frozen=True):
    declarations: tuple[Declaration, ...]


class WrittenCode(Struct, frozen=True):
    text: str = ""
    declared: int = 0
    new: tuple[Declaration, ...] = ()
    is_whole: bool = False


def _declarations_in(code: str) -> list[str]:
    return [found.group().rstrip() for found in _DECLARATION.finditer(code)]


def _add_chunk(code: WrittenCode, event: Event) -> WrittenCode:
    chunk = convert(event.payload, CodeChunk)
    text = code.text + chunk.text
    begun = _declarations_in(text)
    whole = begun if chunk.is_last else begun[:-1]
    new = enumerate(whole[code.declared :], start=code.declared)
    return WrittenCode(
        text=text,
        declared=len(whole),
        new=tuple(Declaration(index=index, source=source) for index, source in new),
        is_whole=chunk.is_last,
    )


def _parses(source: str) -> bool:
    try:
        ast.parse(source)
    except SyntaxError:
        return False
    return True


async def announce(given: Announce, /) -> AsyncIterator[Declaration]:
    for declaration in given.declarations:
        yield declaration


async def check(declaration: Declaration, /) -> AsyncIterator[DeclarationChecked]:
    yield DeclarationChecked(index=declaration.index, is_valid=_parses(declaration.source))


async def publish(artifact: ArtifactReady, /) -> AsyncIterator[ArtifactReady]:
    yield artifact


def _writer(
    task: str, responder: Responder, prompts: Environment, *, deterministic: bool
) -> Producer[None, CodeChunk]:
    async def write(_: None, /) -> AsyncIterator[CodeChunk]:
        prompt = prompts.get_template("write.j2").render(task=task)
        code = (await responder.respond(ModelRequest(prompt=prompt))).text
        for start in range(0, len(code), CHUNK_CHARS):
            end = start + CHUNK_CHARS
            yield CodeChunk(text=code[start:end], is_last=end >= len(code))
            await asyncio.sleep(0)

    return Producer(write, (CodeChunk,), deterministic=deterministic)


ANNOUNCER = Producer(announce, (Declaration,), deterministic=True)
CHECKER = Producer(check, (DeclarationChecked,), deterministic=True)
PUBLISHER = Producer(publish, (ArtifactReady,), deterministic=True)

CODE: View[WrittenCode] = View(
    ViewName("written-code"), WrittenCode, lambda code: code, on=CodeChunk, fold=_add_chunk
)
CHECKS = kind_buffer(DeclarationChecked)


def has_new_declarations(context: Ctx[CodeChunk]) -> bool:
    return bool(context[CODE].new)


def is_whole_and_valid(context: Ctx[DeclarationChecked]) -> bool:
    code, checks = context[CODE], context[CHECKS]
    return (
        code.is_whole
        and len(checks) == code.declared
        and all(checked.is_valid for checked in checks)
    )


class CheckedWriting(Topology):
    def __init__(
        self,
        task: str,
        *,
        writer: Responder,
        prompts: Environment,
        deterministic: bool = False,
    ) -> None:
        writing = _writer(task, writer, prompts, deterministic=deterministic)
        super().__init__(
            producers=(writing, ANNOUNCER, CHECKER, PUBLISHER),
            views=(CODE, CHECKS),
            triggers=(
                Trigger(
                    on=CodeChunk,
                    start=ANNOUNCER,
                    when=Predicate(has_new_declarations),
                    input=lambda context: Announce(declarations=context[CODE].new),
                ),
                Trigger(on=Declaration, start=CHECKER, input=lambda context: context.event),
                Trigger(
                    on=DeclarationChecked,
                    start=PUBLISHER,
                    when=Predicate(is_whole_and_valid),
                    input=lambda context: ArtifactReady(declarations=context[CODE].declared),
                    policy=Once(),
                ),
            ),
            initial=(Initial(writing, None),),
        )
```

### Content assertions

- `uv run --locked --extra dev --python 3.12 python -c "from examples.code_synthesis import CheckedWriting"`
- `sh -c '! grep -nE "dataclass|\bAny\b|\.get\(|BufferView" examples/code_synthesis/writing.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check examples/code_synthesis` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check examples/code_synthesis` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001 examples/code_synthesis` returns 0
- `uv run --locked --extra dev --python 3.12 mypy examples/code_synthesis` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py` returns 0

## observation contract

Card 238 observes the Topology, with a test for each of the three mended faults.

## rules

- 11: what counts as a declaration, and how code is cut into chunks, are decided here and nowhere else.
- 12: `ast.parse` checks a declaration, and `kind_buffer` keeps the checks.
- 15: the old `_DeclCountKey`, a firing policy's key that kept its own copy of the text, is gone; the View holds the state.
- 16: `declared` and `new` are folded from the chunks once; every input is a frozen Struct.
- 18: the writer is a Responder that is handed in.

## done criteria

`CheckedWriting(...)` builds, and no Producer reads a dict.

## notes

The module is cut from `topology.py` because it is a Topology with a decision of its own (form, "The examples"); card 236 writes the Topology around it.

The three faults, each read in the old code:

- A declaration counted as complete when the first indented line of its body had begun. With chunks of 30 characters `def add(a, b):\n    return a + ` was checked, and it does not parse. A declaration is now whole when the next one begins or the writing ends.
- The Trigger fired once for a chunk, with the last declaration only, so a chunk that completed two lost one. The View now holds all the new ones, and one Producer announces them.
- The artifact was ready at the first declaration that passed, so it always said one, and the others could still fail. It is now ready when the code is whole and every declaration has passed.

`DeclarationChecked` takes the place of `TypecheckOk`, which carried `ok=False` for code that failed and checked no types (rule 17).

`await asyncio.sleep(0)` lets the event loop run the checker between two chunks, which is what the example shows. A probe of two small Producers gave "A A A A B B B B" without it and "A A B A B A B B" with it, the same in four runs of four.

The default policy of a Trigger is `PerEvent`, and the default termination is quiescence; both are what this Topology needs.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation is in card 238.
- [x] Two files, one concept.
