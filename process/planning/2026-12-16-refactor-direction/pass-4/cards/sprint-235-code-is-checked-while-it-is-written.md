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

- 006 (creates the package `examples`)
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

- no tag of the vocabulary; the Topology's own events are `CodeChunk`, which gains `is_last`, `Declaration`, `DeclarationChecked`, which takes the place of `TypecheckOk`, `ArtifactReady`, and `ModelUsage`, what the writing cost

### Consumes

- the files under `context_files`

### Invariants

- Each declaration, a function or a class with its decorators, is announced once, whole.
- Code that cannot be read as Python is announced when the writing ends, and refused.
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
import tokenize
from collections.abc import AsyncIterator
from io import StringIO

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
from substrate.models.model_call import ModelRequest, ModelUsage, Responder

CHUNK_CHARS = 10

_DECLARATION_WORDS = frozenset({"async", "class", "def"})
_INDENTATION = {tokenize.INDENT: 1, tokenize.DEDENT: -1}
_BETWEEN_STATEMENTS = frozenset({tokenize.COMMENT, tokenize.NL, tokenize.ENDMARKER})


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
    unfinished: str = ""
    declared: int = 0
    new: tuple[Declaration, ...] = ()
    is_whole: bool = False


class Statement(Struct):
    first_word: str
    first_line: int
    last_line: int = 0


def _statements_in(code: str) -> tuple[list[Statement], bool]:
    statements: list[Statement] = []
    depth, begins = 0, True
    try:
        for token in tokenize.generate_tokens(StringIO(code).readline):
            if token.type in _INDENTATION:
                depth += _INDENTATION[token.type]
            elif token.type == tokenize.NEWLINE:
                begins = True
                if statements:
                    statements[-1].last_line = token.start[0]
            elif begins and token.type not in _BETWEEN_STATEMENTS:
                begins = False
                if depth == 0 and statements and statements[-1].first_word == "@":
                    statements[-1].first_word = token.string
                elif depth == 0:
                    statements.append(Statement(token.string, first_line=token.start[0]))
    except (tokenize.TokenError, SyntaxError):
        return statements, False
    return statements, True


def _declarations(statements: list[Statement], code: str) -> list[str]:
    lines = StringIO(code).readlines()
    return [
        "".join(lines[statement.first_line - 1 : statement.last_line]).rstrip()
        for statement in statements
        if statement.first_word in _DECLARATION_WORDS
    ]


def _whole_and_unfinished(code: str) -> tuple[list[str], str]:
    statements, _ = _statements_in(code)
    if not statements:
        return [], code
    unfinished = StringIO(code).readlines()[statements[-1].first_line - 1 :]
    return _declarations(statements[:-1], code), "".join(unfinished)


def _ended(unfinished: str) -> list[str]:
    statements, is_readable = _statements_in(unfinished)
    return _declarations(statements, unfinished) if is_readable else [unfinished.strip()]


def _add_chunk(code: WrittenCode, event: Event) -> WrittenCode:
    chunk = convert(event.payload, CodeChunk)
    whole, unfinished = _whole_and_unfinished(code.unfinished + chunk.text)
    if chunk.is_last:
        whole += _ended(unfinished)
    new = enumerate(whole, start=code.declared)
    return WrittenCode(
        unfinished=unfinished,
        declared=code.declared + len(whole),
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
) -> Producer[None, CodeChunk | ModelUsage]:
    async def write(_: None, /) -> AsyncIterator[CodeChunk | ModelUsage]:
        prompt = prompts.get_template("write.j2").render(task=task)
        reply = await responder.respond(ModelRequest(prompt=prompt))
        yield reply.usage
        for start in range(0, len(reply.text), CHUNK_CHARS):
            end = start + CHUNK_CHARS
            yield CodeChunk(text=reply.text[start:end], is_last=end >= len(reply.text))
            await asyncio.sleep(0)

    return Producer(write, (CodeChunk, ModelUsage), deterministic=deterministic)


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
- `sh -c '! grep -nE "dataclass|\bAny\b|\.get\(|BufferView|import re$" examples/code_synthesis/writing.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check examples/code_synthesis` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check examples/code_synthesis` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001 examples/code_synthesis` returns 0
- `uv run --locked --extra dev --python 3.12 mypy examples/code_synthesis` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py` returns 0

## observation contract

Card 238 observes the Topology, with a test for each of the three mended faults and for each shape a declaration can have.

## rules

- 11: where a declaration ends, and how code is cut into chunks, are decided here and nowhere else.
- 12: Python's own tokenizer reads the statements and `ast.parse` checks them; `kind_buffer` keeps the checks.
- 14: reading the statements, taking the declarations among them and folding a chunk are functions of their own.
- 15: the old `_DeclCountKey`, a firing policy's key that kept its own copy of the text, is gone; the View holds the state.
- 16: `declared` and `new` are folded from the chunks once; every input is a frozen Struct.
- 18: the writer is a Responder that is handed in.
- 19: the tokenizer's two errors say that the text ends inside a statement or is not Python. Both are caught where they are answered: more text may come, and at the end the text is announced and refused.

## done criteria

`CheckedWriting(...)` builds, and no Producer reads a dict.

## notes

The module is cut from `topology.py` because it is a Topology with a decision of its own (form, "The examples"); card 236 writes the Topology around it.

The three faults, each read in the old code:

- A declaration counted as complete when the first indented line of its body had begun, so half a line was checked. A declaration is now whole when the next statement at the top level begins or the writing ends.
- The Trigger fired once for a chunk, with the last declaration only, so a chunk that completed two lost one. The View now holds all the new ones, and one Producer announces them.
- The artifact was ready at the first declaration that passed, so it always said one, and the others could still fail. It is now ready when the code is whole and every declaration has passed.

A line at the left margin does not by itself begin a statement: it may stand inside brackets or a triple-quoted string, or be a comment. `tokenize` knows these (Python documentation, `tokenize`; the language reference, "Lexical analysis", implicit line joining). It gives `INDENT` and `DEDENT` for the depth and `NEWLINE` for the end of a logical line, and raises where the text breaks off. Only the statement still being written is read again with the next chunk.

A decorator begins the declaration that follows it. A comment between two declarations belongs to neither. Other statements, an import or a call, are not declarations and are not checked; text that cannot be tokenized at all, such as prose with an apostrophe, is announced whole at the end and refused.

`DeclarationChecked` takes the place of `TypecheckOk`, which carried `ok=False` for code that failed and checked no types (rule 17).

`CHUNK_CHARS` is 10, so that the two short functions of the default task are still being written when the first is checked; with 30 they were over in three chunks. `await asyncio.sleep(0)` lets the event loop run the checker between two chunks. Without it the writer gives every chunk first.

`ModelUsage` puts on the record which model wrote the code; the live test of card 240 reads it.

The default policy of a Trigger is `PerEvent`, and the default termination is quiescence; both are what this Topology needs.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation is in card 238.
- [x] Two files, one concept.
