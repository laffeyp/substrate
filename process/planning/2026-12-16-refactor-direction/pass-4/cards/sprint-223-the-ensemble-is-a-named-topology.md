---
id: 223
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 223 — the ensemble is a named Topology

## scope

`examples/ensemble/topology.py` is created with `class Ensemble(Topology)`: the members answer one question at once, the adjudicator starts once a quorum has answered, and its end cancels the members still at work. `examples/ensemble/__init__.py` names the class and its two events.

## prerequisites

- 222 (creates the template `adjudicate.j2`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "The examples"
- `process/planning/2026-12-16-refactor-direction/pass-4/CHUNKS.md`, "What holds in every group"
- `src/substrate/examples/spec_references/ensemble.py`
- `src/substrate/topology/join.py`
- `src/substrate/topologies/code_review/topology.py`, a `Join` used the same way
- `tests/topology/test_run.py`, `Essay`

## signal contract

### Emits

- no tag of the vocabulary; the Topology's own events are `Candidate` and `Verdict`, with the fields they have today, and `ModelUsage`, what each answer cost

### Consumes

- the files under `context_files`

### Invariants

- The adjudicator starts once in a run.
- The module reads no file and chooses no model.

## artifact contract

### Files created

- `examples/ensemble/__init__.py`
- `examples/ensemble/topology.py`

### Files modified

- none

### Edits

**`examples/ensemble/__init__.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The ensemble example: several members answer a question, and an adjudicator picks one."""

from .topology import Candidate, Ensemble, Verdict

__all__ = ["Candidate", "Ensemble", "Verdict"]
```

**`examples/ensemble/topology.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""A Topology whose members answer one question at once, until an adjudicator picks an answer."""

from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator, Mapping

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
    all_completed,
    any_of,
    cancel_all_others,
    completed,
    kind_buffer,
)
from substrate.models.model_call import ModelRequest, ModelUsage, Responder


class Candidate(Struct, frozen=True):
    member: str
    answer: str


class Verdict(Struct, frozen=True):
    chosen: str
    answer: str


class Adjudicate(Struct, frozen=True):
    candidates: tuple[Candidate, ...]


CANDIDATES = kind_buffer(Candidate)


def _member(
    name: str, question: str, responder: Responder, *, linger_seconds: float, deterministic: bool
) -> Producer[None, Candidate | ModelUsage]:
    async def answer(_: None, /) -> AsyncIterator[Candidate | ModelUsage]:
        await asyncio.sleep(linger_seconds)
        reply = await responder.respond(ModelRequest(prompt=question))
        yield reply.usage
        yield Candidate(member=name, answer=reply.text)

    return Producer(answer, (Candidate, ModelUsage), key=name, deterministic=deterministic)


def _adjudicator(
    question: str, responder: Responder, prompts: Environment, *, deterministic: bool
) -> Producer[Adjudicate, Verdict | ModelUsage]:
    async def adjudicate(given: Adjudicate, /) -> AsyncIterator[Verdict | ModelUsage]:
        prompt = prompts.get_template("adjudicate.j2").render(
            question=question, candidates=given.candidates
        )
        reply = await responder.respond(ModelRequest(prompt=prompt))
        yield reply.usage
        named = (candidate for candidate in given.candidates if candidate.member in reply.text)
        chosen = next(named, given.candidates[0])
        yield Verdict(chosen=chosen.member, answer=chosen.answer)

    return Producer(adjudicate, (Verdict, ModelUsage), deterministic=deterministic)


class Ensemble(Topology):
    def __init__(
        self,
        question: str,
        *,
        members: Mapping[str, Responder],
        adjudicator: Responder,
        prompts: Environment,
        quorum: int = 3,
        slow_members: frozenset[str] = frozenset(),
        linger_seconds: float = 0.0,
        deterministic: bool = False,
    ) -> None:
        if quorum > len(members):
            raise ValueError(f"quorum must be <= {len(members)} members, got {quorum}")
        answering = tuple(
            _member(
                name,
                question,
                responder,
                linger_seconds=linger_seconds if name in slow_members else 0.0,
                deterministic=deterministic,
            )
            for name, responder in members.items()
        )
        adjudicating = _adjudicator(question, adjudicator, prompts, deterministic=deterministic)
        quorum_met = Join(on=Candidate, view=CANDIDATES, count=quorum)
        super().__init__(
            producers=(*answering, adjudicating),
            views=(CANDIDATES,),
            triggers=(
                Trigger(
                    on=Candidate,
                    start=adjudicating,
                    when=Predicate(quorum_met.ready),
                    input=lambda context: Adjudicate(context[CANDIDATES]),
                    policy=Once(),
                ),
            ),
            initial=tuple(Initial(member, None) for member in answering),
            termination=any_of(cancel_all_others(completed(adjudicating)), all_completed()),
        )
```

### Content assertions

- `uv run --locked --extra dev --python 3.12 python -c "from examples.ensemble import Candidate, Ensemble, Verdict"`
- `sh -c '! grep -nE "dataclass|\bAny\b|\.get\(" examples/ensemble/topology.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check examples/ensemble` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check examples/ensemble` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001 examples/ensemble` returns 0
- `uv run --locked --extra dev --python 3.12 mypy examples/ensemble` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py` returns 0

## observation contract

Card 225 observes the Topology: when the adjudicator starts, what it picks and whom its end cancels.

## rules

- 11: a caller knows the class and two events; the wording is in the template.
- 12: `Join` waits for the quorum, as the code review does; `kind_buffer`, `cancel_all_others`, `completed` and `all_completed` are the library's.
- 15: the class sets no attribute of its own; `super().__init__` gets every part.
- 16: the adjudicator's input is a frozen Struct.
- 18: the Responders and the environment of the prompts are handed in.
- 19: a quorum that can never be met raises when the Topology is built. The old form finalised without a verdict.

## done criteria

`Ensemble(...)` builds, and its face names it.

## notes

`deterministic` describes the Producers in the record. It switches no code, so rule 14 does not touch it, and the Responders come from the caller in both cases.

`ModelUsage` puts on the record which model gave each answer; the live test of card 227 reads it. Best-of-N, the code review and the research sweep record it already.

A member always awaits its sleep, of no length where it does not linger, so the five start together and then answer. The old body slept only where it lingered, and each member ran to its end before the next began.

The id of the Trigger becomes `adjudicate-ready-on-candidate`, because its rule is now a named one. A reply that names no member still gives the first candidate, as today.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation is in card 225.
- [x] Two files, one concept.
