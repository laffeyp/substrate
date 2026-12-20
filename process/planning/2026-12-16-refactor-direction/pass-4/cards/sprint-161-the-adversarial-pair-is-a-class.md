---
id: 161
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 161 — the adversarial pair is a named Topology

## scope

The package `examples/adversarial_pair/` is created with `topology.py`, which holds the class `AdversarialPair`, its two events and its Producers' bodies. Its templates come in cards 162–164, and it first runs in card 165.

## prerequisites

- 004 (installs Jinja2 with `dev`)
- 006 (creates `examples/`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "The examples"
- `src/substrate/examples/adversarial_pair.py`, the old form
- `tests/topology/test_run.py`, the pattern of a named Topology

## signal contract

### Emits

- `Artifact` (text, version), `Challenge` (issue, version), and `ModelUsage`, the library's, before each, when the class is run

### Consumes

- the files under `context_files`

### Invariants

- The old module is unchanged and works.
- The Trigger that starts a revision is still `refine`.

## artifact contract

### Files created

- `examples/adversarial_pair/__init__.py`
- `examples/adversarial_pair/topology.py`

### Files modified

- none

### Edits

**`examples/adversarial_pair/__init__.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The adversarial pair: a writer and a finder of flaws that answer each other."""

from .topology import AdversarialPair, Artifact, Challenge

__all__ = ["AdversarialPair", "Artifact", "Challenge"]
```

**`examples/adversarial_pair/topology.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""A writer revises an artifact after each flaw a finder names, for a set number of attempts."""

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
    kind_latest,
)
from substrate.models.model_call import ModelRequest, ModelUsage, Responder

_ARTIFACT_LENGTH = 200
_ISSUE_LENGTH = 120


class Artifact(Struct, frozen=True):
    text: str
    version: int


class Challenge(Struct, frozen=True):
    issue: str
    version: int


class Assignment(Struct, frozen=True):
    prior: Artifact | None = None
    challenge: Challenge | None = None

    @property
    def version(self) -> int:
        return 0 if self.prior is None else self.prior.version + 1


class _TriggerName(StrEnum):
    REFINE = "refine"


_LATEST_ARTIFACT = kind_latest(Artifact)
_CHALLENGE = Slot(of=Challenge)


class AdversarialPair(Topology):
    def __init__(
        self,
        *,
        writer: Responder,
        finder: Responder,
        prompts: Environment,
        max_attempts: int = 3,
        deterministic: bool = False,
    ) -> None:
        if max_attempts < 0:
            raise ValueError(f"max_attempts must be >= 0, got {max_attempts}")
        write = Producer(
            _writer(writer, prompts), (Artifact, ModelUsage), deterministic=deterministic
        )
        find = Producer(
            _finder(finder, prompts), (Challenge, ModelUsage), deterministic=deterministic
        )
        super().__init__(
            producers=(write, find),
            views=(_LATEST_ARTIFACT,),
            triggers=(
                Trigger(on=Artifact, start=find, input=lambda context: context.event),
                Trigger(
                    on=Challenge,
                    start=write,
                    when=_has_attempts_left(max_attempts),
                    input=_next_assignment,
                    name=_TriggerName.REFINE,
                ),
            ),
            routes=(Route(on=Challenge, into=_CHALLENGE, transform=lambda challenge: challenge),),
            initial=(Initial(write, Assignment()),),
        )


def _has_attempts_left(max_attempts: int) -> Predicate[Ctx[Challenge]]:
    return Predicate(lambda context: context.event.version < max_attempts)


def _next_assignment(context: Ctx[Challenge]) -> Assignment:
    return Assignment(prior=context[_LATEST_ARTIFACT], challenge=context[_CHALLENGE])


def _writer(
    responder: Responder, prompts: Environment
) -> Callable[[Assignment], AsyncIterator[ModelUsage | Artifact]]:

    async def write(assignment: Assignment) -> AsyncIterator[ModelUsage | Artifact]:
        prompt = _writing_prompt(prompts, assignment)
        reply = await responder.respond(ModelRequest(prompt=prompt))
        yield reply.usage
        yield Artifact(text=reply.text[:_ARTIFACT_LENGTH], version=assignment.version)

    return write


def _writing_prompt(prompts: Environment, assignment: Assignment) -> str:
    if assignment.prior is None or assignment.challenge is None:
        return prompts.get_template("write.j2").render()
    return prompts.get_template("revise.j2").render(
        artifact=assignment.prior.text, flaw=assignment.challenge.issue
    )


def _finder(
    responder: Responder, prompts: Environment
) -> Callable[[Artifact], AsyncIterator[ModelUsage | Challenge]]:

    async def find(artifact: Artifact) -> AsyncIterator[ModelUsage | Challenge]:
        prompt = prompts.get_template("find.j2").render(artifact=artifact.text)
        reply = await responder.respond(ModelRequest(prompt=prompt))
        yield reply.usage
        yield Challenge(issue=_named_issue(reply.text), version=artifact.version)

    return find


def _named_issue(reply: str) -> str:
    lines = reply.strip().splitlines()
    return lines[0][:_ISSUE_LENGTH] if lines else "no flaw found"
```

### Content assertions

- `uv run --locked --extra dev --python 3.12 python -c "from examples.adversarial_pair import AdversarialPair, Artifact, Challenge"`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check examples/adversarial_pair` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check examples/adversarial_pair` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001 examples/adversarial_pair` returns 0
- `uv run --locked --extra dev --python 3.12 mypy examples/adversarial_pair` returns 0

## observation contract

Cards 165, 166, 168 and 169 observe the class.

## rules

- 12: `kind_latest`, `Slot`, `Route`, `Predicate`, the default policies of Trigger and Topology.
- 14: the caller hands over the two Responders; the flag `walkthrough`, which chose them, is gone.
- 16: an input is a Struct. The version of an assignment is worked out from the artifact before it.
- 18: prompts and models are handed in.
- 19: fewer than no attempts are refused before anything runs. No attempts are allowed: the writer writes once and revises nothing.

## done criteria

The class builds its parts from typed parameters and imports no adapter.

## notes

`Challenge.severity` goes. It was worked out from the bytes of `issue`, so it said nothing the issue did not, and nothing read it.

The Slot holds the `Challenge` itself. The finder is handed the `Artifact`. The bodies are still named `write` and `find`, so the kinds of the Producers and the id `find-on-artifact` stay.

Each body now yields the usage of its model call, as `code_evolution` did already. It names the model, so the record says which model answered.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names the example's own events.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] Later cards hold the observation.
- [x] Two files, one concept.
