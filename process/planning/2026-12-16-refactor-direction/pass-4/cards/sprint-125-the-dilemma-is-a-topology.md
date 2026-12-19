---
id: 125
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 125 — the prisoner's dilemma is a named Topology

## scope

`examples/prisoners_dilemma/topology.py` is created. `PrisonersDilemma(Conversation)` takes a Responder for each prisoner, the prompts and the rounds, and records each prisoner's `Decision`. `examples/prisoners_dilemma/__init__.py` gives the class and the event.

## prerequisites

- 109 (creates `Conversation` and `Outcome`)
- 123, 124 (create the two briefs)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "The examples"
- `src/substrate/examples/prisoners_dilemma.py`
- `examples/conversation/topology.py`, as card 109 creates it

## signal contract

### Emits

- `Turn`, and `Decision` with the fields of the old one; no tag of the locked vocabulary is added

### Consumes

- the files under `context_files`

### Invariants

- TALK wins over SILENT when an answer holds both, and an answer with neither records no `Decision`, as before.

## artifact contract

### Files created

- `examples/prisoners_dilemma/topology.py`
- `examples/prisoners_dilemma/__init__.py`

### Files modified

- none

### Edits

**`examples/prisoners_dilemma/topology.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The prisoner's dilemma, in which each of two prisoners says whether to talk or stay silent."""

from __future__ import annotations

import re
from enum import StrEnum

from jinja2 import Environment
from msgspec import Struct

from examples.conversation import Conversation, Outcome, Speaker
from substrate.models.model_call import Responder

ROUNDS = 1
_TALK = re.compile(r"\bTALK\b", re.IGNORECASE)
_SILENT = re.compile(r"STAY\s+SILENT|\bSILENT\b", re.IGNORECASE)


class Choice(StrEnum):
    TALK = "talk"
    SILENT = "silent"


class Decision(Struct, frozen=True):
    prisoner: int
    choice: Choice


def read_decision(text: str, speaker: int) -> Decision | None:
    if _TALK.search(text):
        return Decision(prisoner=speaker, choice=Choice.TALK)
    if _SILENT.search(text):
        return Decision(prisoner=speaker, choice=Choice.SILENT)
    return None


class PrisonersDilemma(Conversation):
    def __init__(
        self,
        alpha: Responder,
        bravo: Responder,
        *,
        prompts: Environment,
        rounds: int = ROUNDS,
        deterministic: bool = False,
    ) -> None:
        super().__init__(
            [
                Speaker(alpha, system=prompts.get_template("alpha.j2").render()),
                Speaker(bravo, system=prompts.get_template("bravo.j2").render()),
            ],
            prompts=prompts,
            rounds=rounds,
            deterministic=deterministic,
            outcome=Outcome(Decision, read_decision),
        )
```

**`examples/prisoners_dilemma/__init__.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The prisoner's dilemma, in which two prisoners each decide to talk or stay silent."""

from .topology import Choice, Decision, PrisonersDilemma

__all__ = ["Choice", "Decision", "PrisonersDilemma"]
```

### Content assertions

- `uv run --locked --extra dev --python 3.12 python -c "from examples.prisoners_dilemma import Choice, Decision, PrisonersDilemma"`
- `uv run --locked --extra dev --python 3.12 python -c "from examples.prompts import prompt_environment as p; e = p('examples.prisoners_dilemma', 'examples.conversation'); from substrate.examples import prisoners_dilemma as old; assert e.get_template('alpha.j2').render() == old._PD_ALPHA_SYS; assert e.get_template('bravo.j2').render() == old._PD_BRAVO_SYS"`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check examples/prisoners_dilemma` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check examples/prisoners_dilemma` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001 examples/prisoners_dilemma` returns 0
- `uv run --locked --extra dev --python 3.12 mypy examples/prisoners_dilemma` returns 0

## observation contract

Card 128 observes the turns and the decisions.

## rules

- 12: the engine is `Conversation`; the class adds the two briefs and the reading of a decision.
- 14: a decision is read with guard clauses, and no flag chooses between a model and a stand-in.
- 15: the class sets no attribute of its own.
- 16: the two choices are an Enum, recorded as the same two words.

## done criteria

`PrisonersDilemma(alpha, bravo, prompts=...)` is a Topology, and its two briefs are the old ones.

## notes

The second assertion compares the templates with the constants of the old module while both stand. It is not kept as a test, because the closing group removes the old module.

`Decision` is the name the event has on every record of this example. It is not `substrate.Decision`, which this module does not import.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation is in card 128.
- [x] Two files, one concept.
