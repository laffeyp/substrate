---
id: 243
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 243 — best-of-N verified is a named Topology

## scope

`examples/best_of_n_verified/topology.py` is created with `class BestOfNVerified(Topology)`, which includes the ready-made best-of-N loop, gives it a drafter that asks a model, and runs until a candidate passes or the rounds are used up. `examples/best_of_n_verified/__init__.py` names the class.

## prerequisites

- 242 (creates `verification.py` and the package's face)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-4/CHUNKS.md`, "What holds in every group"
- `src/substrate/examples/best_of_n_verified.py`
- `src/substrate/topologies/best_of_n/topology.py`
- `src/substrate/topologies/coding_flow/topology.py`, `coding_flow_topology`, which includes the loop the same way
- `examples/best_of_n_verified/verification.py` and `examples/best_of_n_verified/__init__.py`, as card 242 creates them

## signal contract

### Emits

- no tag of the vocabulary; the events are those of `best_of_n_topology`: `Draft`, `Candidate`, `Verdict`, `Solved`, `Exhausted` and `ModelUsage`

### Consumes

- the files under `context_files`

### Invariants

- `src/substrate/examples/best_of_n_verified.py` and `src/substrate/topologies/best_of_n/` do not change.
- A drafter that raises gives a `Candidate` that says so, and no `ModelUsage`.

## artifact contract

### Files created

- `examples/best_of_n_verified/topology.py`

### Files modified

- `examples/best_of_n_verified/__init__.py`

### Edits

**`examples/best_of_n_verified/topology.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""A Topology that drafts an answer N times, verifies each draft, and corrects until one passes."""

from __future__ import annotations

from collections.abc import AsyncIterator, Callable

from jinja2 import Environment
from msgspec import convert

from substrate import Initial, Topology, any_of, on_failure, quiescence, threshold_count
from substrate.models.model_call import ModelRequest, ModelUsage, Responder
from substrate.topologies.best_of_n import Candidate, Draft, Verdict, best_of_n_topology

from .verification import Verify


def _draft_failed(given: dict[str, object], error: Exception) -> Candidate:
    asked = convert(given, Draft)
    response = f"(draft failed: {type(error).__name__})"
    return Candidate(round=asked.round, slot=asked.slot, response=response)


def _draft_by_model(
    task: str, drafter: Responder, prompts: Environment
) -> Callable[[dict[str, object]], AsyncIterator[Candidate | ModelUsage]]:
    async def draft(given: dict[str, object]) -> AsyncIterator[Candidate | ModelUsage]:
        asked = convert(given, Draft)
        prompt = prompts.get_template("draft.j2").render(task=task, context=asked.context)
        reply = await drafter.respond(ModelRequest(prompt=prompt))
        yield reply.usage
        yield Candidate(round=asked.round, slot=asked.slot, response=reply.text)

    return on_failure(draft, emit=_draft_failed)


class BestOfNVerified(Topology):
    def __init__(
        self,
        task: str,
        *,
        drafter: Responder,
        verify: Verify,
        prompts: Environment,
        n: int = 3,
        max_rounds: int = 2,
        deterministic: bool = False,
    ) -> None:
        if n < 1:
            raise ValueError(f"n must be >= 1, got {n}")
        loop = best_of_n_topology(
            n=n,
            max_rounds=max_rounds,
            draft_body=_draft_by_model(task, drafter, prompts),
            validate_body=verify(task),
            validator_emits=(Verdict, ModelUsage),
            deterministic=deterministic,
        )
        seeder = loop.producers[0]
        super().__init__(
            includes=(loop,),
            initial=(Initial(seeder, None),),
            termination=any_of(
                threshold_count("Solved", 1), threshold_count("Exhausted", 1), quiescence()
            ),
        )
```

**`examples/best_of_n_verified/__init__.py`**, from the first import to the end of the file, as card 242 leaves it. Old:

```python
from .verification import read_verdict, verify_by_check, verify_by_model

__all__ = ["read_verdict", "verify_by_check", "verify_by_model"]
```

New:

```python
from .topology import BestOfNVerified
from .verification import read_verdict, verify_by_check, verify_by_model

__all__ = ["BestOfNVerified", "read_verdict", "verify_by_check", "verify_by_model"]
```

### Content assertions

- `uv run --locked --extra dev --python 3.12 python -c "from examples.best_of_n_verified import BestOfNVerified"`
- `sh -c '! grep -nE "best_of_n_fragment|dataclass|\bAny\b|\.get\(" examples/best_of_n_verified/topology.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check examples/best_of_n_verified` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check examples/best_of_n_verified` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001 examples/best_of_n_verified` returns 0
- `uv run --locked --extra dev --python 3.12 mypy examples/best_of_n_verified` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py` returns 0

## observation contract

Card 245 observes the Topology: a solved run, a corrected one, an exhausted one and one whose model fails.

## rules

- 12: `best_of_n_topology` is included, as `coding_flow_topology` includes it; `Draft` already has the fields of the drafter's input.
- 15: the class sets no attribute of its own.
- 16: the input is turned into a `Draft` where it enters the body. The class gives its one task to the drafter and to the verifier, so a draft is never verified against another.
- 18: the drafter, the way to verify and the prompts are handed in.
- 19: a number of candidates below one raises when the Topology is built.

## done criteria

`BestOfNVerified(...)` builds around the loop, with the loop's Producers, View and Triggers.

## notes

`includes=` takes over the loop's parts but not its start or its end, of which the loop has neither. So the class starts the loop's first Producer, the seeder, and gives the termination.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation is in card 245.
- [x] Two files, one concept.
