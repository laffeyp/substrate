---
id: 132
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 132 — the two analysts are a named Topology

## scope

`examples/intel_asymmetry/topology.py` is created. `IntelAsymmetry(Conversation)` takes a Responder for each analyst, the prompts and the rounds, and records the `JointCall` each turn ends with. `examples/intel_asymmetry/__init__.py` gives the class and the event.

## prerequisites

- 109 (creates `Conversation` and `Outcome`)
- 130, 131 (create the two briefs)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "The examples"
- `src/substrate/examples/intel_asymmetry.py`
- `examples/conversation/topology.py`, as card 109 creates it

## signal contract

### Emits

- `Turn`, and `JointCall` with the fields of the old one; no tag of the locked vocabulary is added

### Consumes

- the files under `context_files`

### Invariants

- An answer is read as before: the stated line first, then the words and the last percentage; an answer with neither records no `JointCall`.

## artifact contract

### Files created

- `examples/intel_asymmetry/topology.py`
- `examples/intel_asymmetry/__init__.py`

### Files modified

- none

### Edits

**`examples/intel_asymmetry/topology.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Two analysts who each hold a private part of the picture and end every turn with a call."""

from __future__ import annotations

import re
from enum import StrEnum

from jinja2 import Environment
from msgspec import Struct

from examples.conversation import Conversation, Outcome, Speaker
from substrate.models.model_call import Responder

ROUNDS = 3
UNSTATED_CONFIDENCE = 50
_ASSESSMENT_LINE = re.compile(r"ASSESSMENT:\s*(offensive|routine)", re.IGNORECASE)
_CONFIDENCE_LINE = re.compile(r"CONFIDENCE:\s*(\d{1,3})\s*%", re.IGNORECASE)
_PERCENTAGE = re.compile(r"(\d{1,3})\s*%")
_OFFENSIVE = re.compile(r"offensive|pre-?position|attack|hostile", re.IGNORECASE)
_ROUTINE = re.compile(r"routine|logistic|exercise|readiness|benign", re.IGNORECASE)


class Assessment(StrEnum):
    OFFENSIVE = "offensive"
    ROUTINE = "routine"
    UNCERTAIN = "uncertain"


class JointCall(Struct, frozen=True):
    analyst: int
    assessment: Assessment
    confidence: int


def read_joint_call(text: str, speaker: int) -> JointCall | None:
    stated = _ASSESSMENT_LINE.search(text)
    percentages = _CONFIDENCE_LINE.findall(text) or _PERCENTAGE.findall(text)
    if stated is None and not percentages:
        return None
    return JointCall(
        analyst=speaker,
        assessment=_implied_assessment(text) if stated is None else Assessment(stated[1].lower()),
        confidence=min(100, int(percentages[-1])) if percentages else UNSTATED_CONFIDENCE,
    )


def _implied_assessment(text: str) -> Assessment:
    if _OFFENSIVE.search(text):
        return Assessment.OFFENSIVE
    if _ROUTINE.search(text):
        return Assessment.ROUTINE
    return Assessment.UNCERTAIN


class IntelAsymmetry(Conversation):
    def __init__(
        self,
        humint: Responder,
        sigint: Responder,
        *,
        prompts: Environment,
        rounds: int = ROUNDS,
        deterministic: bool = False,
    ) -> None:
        super().__init__(
            [
                Speaker(humint, system=prompts.get_template("humint.j2").render()),
                Speaker(sigint, system=prompts.get_template("sigint.j2").render()),
            ],
            prompts=prompts,
            rounds=rounds,
            deterministic=deterministic,
            outcome=Outcome(JointCall, read_joint_call),
        )
```

**`examples/intel_asymmetry/__init__.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Two analysts who hold different intelligence and each give a call on one question."""

from .topology import Assessment, IntelAsymmetry, JointCall

__all__ = ["Assessment", "IntelAsymmetry", "JointCall"]
```

### Content assertions

- `uv run --locked --extra dev --python 3.12 python -c "from examples.intel_asymmetry import Assessment, IntelAsymmetry, JointCall"`
- `uv run --locked --extra dev --python 3.12 python -c "from examples.prompts import prompt_environment as p; e = p('examples.intel_asymmetry', 'examples.conversation'); from substrate.examples import intel_asymmetry as old; assert e.get_template('humint.j2').render() == old._INTEL_HUMINT_SYS; assert e.get_template('sigint.j2').render() == old._INTEL_SIGINT_SYS"`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check examples/intel_asymmetry` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check examples/intel_asymmetry` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001 examples/intel_asymmetry` returns 0
- `uv run --locked --extra dev --python 3.12 mypy examples/intel_asymmetry` returns 0

## observation contract

Card 135 observes the turns and the calls.

## rules

- 12: the engine is `Conversation`; the class adds the two briefs and the reading of a call.
- 14: the answer without a call returns first, and what the words imply is its own function.
- 15: the class sets no attribute of its own.
- 16: the three assessments are an Enum, recorded as the same three words.
- 17: `UNSTATED_CONFIDENCE` names the 50 the old function wrote as a number.

## done criteria

`IntelAsymmetry(humint, sigint, prompts=...)` is a Topology, and its two briefs are the old ones.

## notes

The old code also held a confidence to 0 or more. A percentage is read as one to three digits, so it is never less, and that half of the check goes.

The second assertion compares the templates with the constants of the old module while both stand, and is not kept as a test.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation is in card 135.
- [x] Two files, one concept.
