---
id: 255
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 255 — the research sweep is a named Topology

## scope

`examples/research_sweep/topology.py` is created with `class ResearchSweep(Topology)`: one reader for each document, a critic once every finding is in, and a synthesizer. `examples/research_sweep/__init__.py` names the class, the document and the events.

## prerequisites

- 001 (creates `producer/error_to_event.py`, whose `on_failure` `substrate` exports)
- 253, 254 (create the templates)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "The examples"
- `process/planning/2026-12-16-refactor-direction/pass-4/CHUNKS.md`, "What holds in every group"
- `src/substrate/examples/research_sweep.py`
- `src/substrate/topology/join.py`
- `src/substrate/producer/error_to_event.py`, as card 001 creates it

## signal contract

### Emits

- no tag of the vocabulary; the Topology's own events are `ReadRequest`, `Finding`, `Gaps` and `Synthesis`, with the fields they have today, and `ModelUsage`

### Consumes

- the files under `context_files`

### Invariants

- `src/substrate/examples/research_sweep.py` does not change.
- A model that fails leaves an event that says so and no `ModelUsage`, and the sweep goes on.

## artifact contract

### Files created

- `examples/research_sweep/__init__.py`
- `examples/research_sweep/topology.py`

### Files modified

- none

### Edits

**`examples/research_sweep/__init__.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The research sweep example: documents are read at once, criticized, and made one answer."""

from .topology import Document, Finding, Gaps, ReadRequest, ResearchSweep, Synthesis

__all__ = ["Document", "Finding", "Gaps", "ReadRequest", "ResearchSweep", "Synthesis"]
```

**`examples/research_sweep/topology.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""A Topology that reads each document, names the gaps between them, and answers a question."""

from __future__ import annotations

from collections.abc import AsyncIterator, Sequence

from jinja2 import Environment
from msgspec import Struct

from substrate import (
    Initial,
    Join,
    Once,
    Predicate,
    Producer,
    Topology,
    Trigger,
    any_of,
    kind_buffer,
    on_failure,
    quiescence,
    threshold_count,
)
from substrate.models.model_call import ModelRequest, ModelUsage, Responder


class Document(Struct, frozen=True):
    source: str
    content: str


class ReadRequest(Struct, frozen=True):
    index: int
    source: str
    content: str


class Finding(Struct, frozen=True):
    index: int
    source: str
    note: str


class Gaps(Struct, frozen=True):
    note: str


class Synthesis(Struct, frozen=True):
    text: str


class Sweep(Struct, frozen=True):
    documents: tuple[Document, ...]


class Critique(Struct, frozen=True):
    findings: tuple[Finding, ...]


class Synthesize(Struct, frozen=True):
    findings: tuple[Finding, ...]
    gaps: str


async def hand_out(sweep: Sweep, /) -> AsyncIterator[ReadRequest]:
    for index, document in enumerate(sweep.documents):
        yield ReadRequest(index=index, source=document.source, content=document.content)


SEEDER = Producer(hand_out, (ReadRequest,), deterministic=True)
FINDINGS = kind_buffer(Finding)


def _read_failed(request: ReadRequest, error: Exception) -> Finding:
    note = f"(read failed: {type(error).__name__})"
    return Finding(index=request.index, source=request.source, note=note)


def _critique_failed(_: Critique, error: Exception) -> Gaps:
    return Gaps(note=f"(critic failed: {type(error).__name__})")


def _synthesis_failed(_: Synthesize, error: Exception) -> Synthesis:
    return Synthesis(text=f"(synthesis failed: {type(error).__name__})")


def _reader(
    question: str, responder: Responder, prompts: Environment, *, deterministic: bool
) -> Producer[ReadRequest, Finding | ModelUsage]:
    async def read(request: ReadRequest) -> AsyncIterator[Finding | ModelUsage]:
        prompt = prompts.get_template("read.j2").render(
            question=question, source=request.source, content=request.content
        )
        reply = await responder.respond(ModelRequest(prompt=prompt))
        yield reply.usage
        note = reply.text.strip() or "(no contribution)"
        yield Finding(index=request.index, source=request.source, note=note)

    body = on_failure(read, emit=_read_failed)
    return Producer(body, (Finding, ModelUsage), deterministic=deterministic)


def _critic(
    question: str, responder: Responder, prompts: Environment, *, deterministic: bool
) -> Producer[Critique, Gaps | ModelUsage]:
    async def criticize(given: Critique) -> AsyncIterator[Gaps | ModelUsage]:
        prompt = prompts.get_template("critique.j2").render(
            question=question, findings=given.findings
        )
        reply = await responder.respond(ModelRequest(prompt=prompt))
        yield reply.usage
        yield Gaps(note=reply.text.strip() or "(no gaps named)")

    body = on_failure(criticize, emit=_critique_failed)
    return Producer(body, (Gaps, ModelUsage), deterministic=deterministic)


def _synthesizer(
    question: str, responder: Responder, prompts: Environment, *, deterministic: bool
) -> Producer[Synthesize, Synthesis | ModelUsage]:
    async def synthesize(given: Synthesize) -> AsyncIterator[Synthesis | ModelUsage]:
        prompt = prompts.get_template("synthesize.j2").render(
            question=question, findings=given.findings, gaps=given.gaps
        )
        reply = await responder.respond(ModelRequest(prompt=prompt))
        yield reply.usage
        yield Synthesis(text=reply.text.strip() or "(empty synthesis)")

    body = on_failure(synthesize, emit=_synthesis_failed)
    return Producer(body, (Synthesis, ModelUsage), deterministic=deterministic)


class ResearchSweep(Topology):
    def __init__(
        self,
        question: str,
        documents: Sequence[Document],
        *,
        reader: Responder,
        critic: Responder,
        synthesizer: Responder,
        prompts: Environment,
        deterministic: bool = False,
    ) -> None:
        if not documents:
            raise ValueError("`documents` is empty: there is nothing to sweep")
        reading = _reader(question, reader, prompts, deterministic=deterministic)
        criticizing = _critic(question, critic, prompts, deterministic=deterministic)
        synthesizing = _synthesizer(question, synthesizer, prompts, deterministic=deterministic)
        all_read = Join(on=Finding, view=FINDINGS, count=len(documents))
        super().__init__(
            producers=(SEEDER, reading, criticizing, synthesizing),
            views=(FINDINGS,),
            triggers=(
                Trigger(on=ReadRequest, start=reading, input=lambda context: context.event),
                Trigger(
                    on=Finding,
                    start=criticizing,
                    when=Predicate(all_read.ready),
                    input=lambda context: Critique(findings=context[FINDINGS]),
                    policy=Once(),
                ),
                Trigger(
                    on=Gaps,
                    start=synthesizing,
                    input=lambda context: Synthesize(
                        findings=context[FINDINGS], gaps=context.event.note
                    ),
                    policy=Once(),
                ),
            ),
            initial=(Initial(SEEDER, Sweep(documents=tuple(documents))),),
            termination=any_of(threshold_count("Synthesis", 1), quiescence()),
        )
```

### Content assertions

- `uv run --locked --extra dev --python 3.12 python -c "from examples.research_sweep import Document, ResearchSweep"`
- `sh -c '! grep -nE "KindBuffer|dataclass|\bAny\b|\.get\(|read_text" examples/research_sweep/topology.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check examples/research_sweep` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check examples/research_sweep` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001 examples/research_sweep` returns 0
- `uv run --locked --extra dev --python 3.12 mypy examples/research_sweep` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py` returns 0

## observation contract

Card 257 observes the Topology: the order of its events, what each model is shown and what is left when one fails.

## rules

- 12: `Join` waits for the last finding, `kind_buffer` keeps them, and `on_failure` turns an error into an event.
- 14: each Producer has a function that makes it, and the class names the parts.
- 16: every input is a frozen Struct, and a document is one, not a pair of strings.
- 18: the documents are handed in as text; who reads the files is card 258's.
- 19: a sweep over nothing raises when it is built.

## done criteria

`ResearchSweep(...)` builds, and no Producer reads a dict.

## notes

The policy `all_completed` is gone from the termination: a run in which everything has completed is also quiescent, so `quiescence` ended it as well.

The Producers are now named `hand-out`, `read`, `criticize` and `synthesize`, after their bodies, and the View `kind-buffer-finding`. The Triggers take the ids the library derives: `read-on-read-request`, `criticize-ready-on-finding` and `synthesize-on-gaps`.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation is in card 257.
- [x] Two files, one concept.
