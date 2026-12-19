---
id: 106
status: pending
phase: 4
pass_kind: functional
---

# Sprint 106 — the repair cue is an instrument with its own parts

## scope

`examples/conversation/instruments/repair.py` is created. `RepairDetector` is a Topology that a conversation includes: after each Turn its Producer records a `Repair`, misaligned in the even rounds, and its Route stages it for the next speaker.

## prerequisites

- 102 (creates `events.py`)
- 105 (changes `instruments/__init__.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/examples/conversation/instruments/repair.py`
- `src/substrate/examples/natural_conversation.py`, `_emergence_instruments`
- `examples/conversation/events.py`, as card 102 creates it
- `examples/conversation/instruments/__init__.py`, as card 105 leaves it

## signal contract

### Emits

- `Repair`, an application event with the fields of the old one; no tag of the locked vocabulary is added

### Consumes

- the files under `context_files`

### Invariants

- The status alternates with the round as before, and the two statuses and the note are recorded as the same text.

## artifact contract

### Files created

- `examples/conversation/instruments/repair.py`

### Files modified

- `examples/conversation/instruments/__init__.py`

### Edits

**`examples/conversation/instruments/repair.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The instrument that calls for repair after each Turn of an even round: a cue, not a judgment."""

from __future__ import annotations

from collections.abc import AsyncIterator
from enum import StrEnum

from msgspec import Struct

from substrate import Producer, Route, Slot, Topology, Trigger

from ..events import Turn

MISALIGNMENT_NOTE = "deterministic misalignment cue (round parity)"


class RepairStatus(StrEnum):
    OK = "ok"
    MISALIGNED = "misaligned"


class Repair(Struct, frozen=True):
    status: RepairStatus
    note: str
    round: int


REPAIR = Slot(of=Repair)


async def detect_misalignment(turn: Turn) -> AsyncIterator[Repair]:
    if turn.round % 2 == 0:
        yield Repair(status=RepairStatus.MISALIGNED, note=MISALIGNMENT_NOTE, round=turn.round)
    else:
        yield Repair(status=RepairStatus.OK, note="", round=turn.round)


class RepairDetector(Topology):
    def __init__(self) -> None:
        detector = Producer(detect_misalignment, (Repair,), deterministic=True)
        super().__init__(
            producers=(detector,),
            triggers=(Trigger(on=Turn, start=detector, input=lambda context: context.event),),
            routes=(Route(on=Repair, into=REPAIR, transform=lambda repair: repair),),
        )
```

**`examples/conversation/instruments/__init__.py`**, from the second import to the end, as card 105 leaves it. Old:

```python
from .exceptions import ScoringError
from .scoring import ScoringRule, select_scoring_rule

__all__ = [
    "COMMON_GROUND",
    "CommonGround",
    "CommonGroundKeeper",
    "ScoringError",
```

New:

```python
from .exceptions import ScoringError
from .repair import REPAIR, Repair, RepairDetector
from .scoring import ScoringRule, select_scoring_rule

__all__ = [
    "COMMON_GROUND",
    "REPAIR",
    "CommonGround",
    "CommonGroundKeeper",
    "Repair",
    "RepairDetector",
    "ScoringError",
```

### Content assertions

- `uv run --locked --extra dev --python 3.12 python -c "from examples.conversation.instruments import RepairDetector; assert [t.id for t in RepairDetector().triggers] == ['detect-misalignment-on-turn']"`
- `sh -c '! grep -nE "Responder|Fragment|Any" examples/conversation/instruments/repair.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check examples/conversation/instruments` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check examples/conversation/instruments` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001 examples/conversation/instruments` returns 0
- `uv run --locked --extra dev --python 3.12 mypy examples/conversation/instruments` returns 0

## observation contract

Card 113 observes the event, its Trigger and what the next speaker is given.

## rules

- 11: the two parameters of the old factory, `ci_status` and `alternate`, go: one example used it, always alternating.
- 14: the body asks no model whose answer it would throw away.
- 16: the status is an Enum, and the input is the Turn itself.

## done criteria

A conversation gets its repair cue by including one Topology.

## notes

The Producer's kind was `repair`, pinned by an Enum; it is now `detect-misalignment`. As in card 105, the discarded model call goes, and the instrument takes no Responder.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation is in card 113.
- [x] Two files, one concept.
