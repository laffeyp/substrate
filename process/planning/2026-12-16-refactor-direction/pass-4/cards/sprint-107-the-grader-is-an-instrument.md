---
id: 107
status: pending
phase: 4
pass_kind: functional
---

# Sprint 107 — the grader is an instrument, and a Grade names its speaker

## scope

`examples/conversation/instruments/grader.py` is created. `Grader` is a Topology that a conversation includes: after each Turn its Producer records a `Grade`. `losses_by_speaker` scores a record's Grades under one rule. This card finishes `instruments/__init__.py`.

## prerequisites

- 102 (creates `events.py`)
- 104 (creates `scoring.py`)
- 106 (changes `instruments/__init__.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/examples/conversation/instruments/grader.py`
- `src/substrate/examples/conversation/score.py`
- `examples/conversation/events.py`, as card 102 creates it
- `examples/conversation/instruments/scoring.py`, as card 104 creates it
- `examples/conversation/instruments/__init__.py`, as card 106 leaves it

## signal contract

### Emits

- `Grade`, an application event; no tag of the locked vocabulary is added

### Consumes

- the files under `context_files`

### Invariants

- The confidence and the outcome are computed from the Turn's bytes as before.

## artifact contract

### Files created

- `examples/conversation/instruments/grader.py`

### Files modified

- `examples/conversation/instruments/__init__.py`

### Edits

**`examples/conversation/instruments/grader.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The instrument that grades each Turn from its bytes, and the loss of each speaker's Grades."""

from __future__ import annotations

from collections import defaultdict
from collections.abc import AsyncIterator, Iterable, Mapping

from msgspec import Struct

from substrate import Producer, Topology, Trigger

from ..events import Turn
from .scoring import ScoringRule, calibration_loss


class Grade(Struct, frozen=True):
    speaker: int
    round: int
    prior_confidence: float
    observed_outcome: float


async def grade_turn(turn: Turn) -> AsyncIterator[Grade]:
    total = sum(turn.text.encode())
    yield Grade(
        speaker=turn.speaker,
        round=turn.round,
        prior_confidence=(total % 90 + 5) / 100.0,
        observed_outcome=float((total >> 1) & 1),
    )


class Grader(Topology):
    def __init__(self) -> None:
        grader = Producer(grade_turn, (Grade,), deterministic=True)
        super().__init__(
            producers=(grader,),
            triggers=(Trigger(on=Turn, start=grader, input=lambda context: context.event),),
        )


def losses_by_speaker(grades: Iterable[Grade], rule: ScoringRule) -> Mapping[int, list[float]]:
    losses: defaultdict[int, list[float]] = defaultdict(list)
    for grade in grades:
        loss = calibration_loss(rule, grade.prior_confidence, grade.observed_outcome)
        losses[grade.speaker].append(loss)
    return losses
```

**`examples/conversation/instruments/__init__.py`**, the second import, as card 106 leaves it. Old:

```python
from .exceptions import ScoringError
```

New:

```python
from .exceptions import ScoringError
from .grader import Grade, Grader, losses_by_speaker
```

**`examples/conversation/instruments/__init__.py`**, in `__all__`, as card 106 leaves it. Old:

```python
    "CommonGroundKeeper",
    "Repair",
    "RepairDetector",
    "ScoringError",
    "ScoringRule",
    "select_scoring_rule",
```

New:

```python
    "CommonGroundKeeper",
    "Grade",
    "Grader",
    "Repair",
    "RepairDetector",
    "ScoringError",
    "ScoringRule",
    "losses_by_speaker",
    "select_scoring_rule",
```

### Content assertions

- `uv run --locked --extra dev --python 3.12 python -c "from examples.conversation.instruments import Grader; assert [t.id for t in Grader().triggers] == ['grade-turn-on-turn']"`
- `sh -c '! grep -nE "Responder|Fragment|Any" examples/conversation/instruments/grader.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check examples/conversation/instruments` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check examples/conversation/instruments` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001 examples/conversation/instruments` returns 0
- `uv run --locked --extra dev --python 3.12 mypy examples/conversation/instruments` returns 0

## observation contract

Card 112 observes the Grades and their losses.

## rules

- 12: `defaultdict` groups the losses, as the rule's own example does.
- 14: the body asks no model whose answer it would throw away.
- 16: the speaker and the round are fields. The old `claim` joined them into the text `S1-r1`, which the score command took apart again to find the speaker.

## done criteria

A conversation gets its Grades by including one Topology, and the Grades of a record are scored by one call.

## notes

`Grade` loses `claim` and gains `speaker`; its other three fields stand. Only the score command read the claim (card 110 writes the new one), and no file of substrate-ui names a `Grade`. The new record of `natural_conversation` is made with the new form.

The Producer's kind was `grader`, pinned by an Enum; it is now `grade-turn`. The old body graded the last Turn of the whole transcript, which is the Turn that fired the Trigger, so the input is that Turn.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation is in card 112.
- [x] Two files, one concept.
