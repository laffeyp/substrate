---
id: 105
status: pending
phase: 4
pass_kind: functional
---

# Sprint 105 — the common ground is an instrument with its own parts

## scope

`examples/conversation/instruments/common_ground.py` is created. `CommonGroundKeeper` is a Topology that a conversation includes: after each Turn its Producer records the last three Turns as `CommonGround`, and its Route stages that for the next speaker.

## prerequisites

- 102 (creates `events.py`)
- 104 (changes `instruments/__init__.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/examples/conversation/instruments/common_ground.py`
- `src/substrate/examples/conversation/engine.py`, `instrument`
- `src/substrate/examples/natural_conversation.py`, `_emergence_instruments`
- `examples/conversation/events.py`, as card 102 creates it
- `examples/conversation/instruments/__init__.py`, as card 104 leaves it

## signal contract

### Emits

- `CommonGround`, an application event with the fields of the old one; no tag of the locked vocabulary is added

### Consumes

- the files under `context_files`

### Invariants

- The facts are the last three Turns, each cut to 40 characters, as before.

## artifact contract

### Files created

- `examples/conversation/instruments/common_ground.py`

### Files modified

- `examples/conversation/instruments/__init__.py`

### Edits

**`examples/conversation/instruments/common_ground.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The instrument that keeps the last three Turns, cut short, as a conversation's common ground."""

from __future__ import annotations

from collections.abc import AsyncIterator

from msgspec import Struct

from substrate import Ctx, Producer, Route, Slot, Topology, Trigger

from ..events import TRANSCRIPT, Turn

TURNS_KEPT = 3
FACT_MAX_CHARACTERS = 40


class RecentTurns(Struct, frozen=True):
    turns: tuple[Turn, ...]


class CommonGround(Struct, frozen=True):
    facts: tuple[str, ...]
    round: int


COMMON_GROUND = Slot(of=CommonGround)


async def keep_common_ground(recent: RecentTurns) -> AsyncIterator[CommonGround]:
    facts = tuple(f"S{turn.speaker}: {turn.text[:FACT_MAX_CHARACTERS]}" for turn in recent.turns)
    yield CommonGround(facts=facts, round=recent.turns[-1].round)


def _recent_turns(context: Ctx[Turn]) -> RecentTurns:
    return RecentTurns(turns=context[TRANSCRIPT][-TURNS_KEPT:])


class CommonGroundKeeper(Topology):
    def __init__(self) -> None:
        keeper = Producer(keep_common_ground, (CommonGround,), deterministic=True)
        super().__init__(
            producers=(keeper,),
            triggers=(Trigger(on=Turn, start=keeper, input=_recent_turns),),
            routes=(Route(on=CommonGround, into=COMMON_GROUND, transform=lambda ground: ground),),
        )
```

**`examples/conversation/instruments/__init__.py`**, from the first import to the end, as card 104 leaves it. Old:

```python
from .exceptions import ScoringError
from .scoring import ScoringRule, select_scoring_rule

__all__ = ["ScoringError", "ScoringRule", "select_scoring_rule"]
```

New:

```python
from .common_ground import COMMON_GROUND, CommonGround, CommonGroundKeeper
from .exceptions import ScoringError
from .scoring import ScoringRule, select_scoring_rule

__all__ = [
    "COMMON_GROUND",
    "CommonGround",
    "CommonGroundKeeper",
    "ScoringError",
    "ScoringRule",
    "select_scoring_rule",
]
```

### Content assertions

- `uv run --locked --extra dev --python 3.12 python -c "from examples.conversation.instruments import CommonGroundKeeper; assert [t.id for t in CommonGroundKeeper().triggers] == ['keep-common-ground-on-turn']"`
- `sh -c '! grep -nE "Responder|Fragment|Any" examples/conversation/instruments/common_ground.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check examples/conversation/instruments` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check examples/conversation/instruments` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001 examples/conversation/instruments` returns 0
- `uv run --locked --extra dev --python 3.12 mypy examples/conversation/instruments` returns 0

## observation contract

Card 113 observes the event, its Trigger and what the next speaker is given.

## rules

- 11: the Producer, its Trigger, its Route and its Slot are in one module; a conversation includes the whole.
- 14: the old body asked a Responder and threw the answer away; the body now does its one job.
- 16: the input is a frozen Struct, and the round is read from the last Turn, not passed beside it.

## done criteria

A conversation gets its common ground by including one Topology.

## notes

The old instrument called `responder.respond(...)` and used nothing of the answer, so the call goes and the instrument takes no Responder. It computes its event from its input, so it is declared deterministic whatever model the speakers use.

The Producer's kind was `common-ground`, pinned by an Enum; it is now `keep-common-ground`, from the body's name, and the Trigger's id follows from it. The input holds the three Turns it uses, where it held all of them.

`TRANSCRIPT` is not among the instrument's Views: the conversation that includes it holds the View, and the context finds it by its name.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation is in card 113.
- [x] Two files, one concept.
