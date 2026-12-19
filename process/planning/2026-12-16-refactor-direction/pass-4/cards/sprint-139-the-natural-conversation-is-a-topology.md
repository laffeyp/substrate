---
id: 139
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 139 — the natural conversation is a named Topology

## scope

`examples/natural_conversation/topology.py` is created. `NaturalConversation(Conversation)` takes two Responders, the prompts, the topic, the rounds and the instruments that listen, and `INSTRUMENTS` holds the three of the example. `examples/natural_conversation/__init__.py` gives both.

## prerequisites

- 109 (creates `Conversation`)
- 138 (creates the brief)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "The examples"
- `src/substrate/examples/natural_conversation.py`
- `examples/conversation/topology.py`, as card 109 creates it
- `examples/conversation/instruments/__init__.py`, as card 107 leaves it

## signal contract

### Emits

- `Turn`, and with the instruments `CommonGround`, `Repair` and `Grade`; no tag of the locked vocabulary is added

### Consumes

- the files under `context_files`

### Invariants

- The two ways of running differ in the instruments and in nothing else.

## artifact contract

### Files created

- `examples/natural_conversation/topology.py`
- `examples/natural_conversation/__init__.py`

### Files modified

- none

### Edits

**`examples/natural_conversation/topology.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Two speakers on one topic, run with or without three instruments to show what they change."""

from __future__ import annotations

from collections.abc import Iterable

from jinja2 import Environment

from examples.conversation import Conversation, Speaker
from examples.conversation.instruments import CommonGroundKeeper, Grader, RepairDetector
from substrate import Topology
from substrate.models.model_call import Responder

TOPIC = (
    "Is consciousness substrate-independent — could the same conscious experience arise in "
    "silicon, biological neurons, or a slow paper-and-pencil simulation, or is it tied to the "
    "wetware it evolved in?"
)
ROUNDS = 4
INSTRUMENTS = (CommonGroundKeeper(), RepairDetector(), Grader())


class NaturalConversation(Conversation):
    def __init__(
        self,
        first: Responder,
        second: Responder,
        *,
        prompts: Environment,
        topic: str = TOPIC,
        rounds: int = ROUNDS,
        deterministic: bool = False,
        instruments: Iterable[Topology] = (),
    ) -> None:
        brief = prompts.get_template("speaker.j2")
        super().__init__(
            [
                Speaker(responder, system=brief.render(speaker=number, topic=topic))
                for number, responder in enumerate((first, second), start=1)
            ],
            prompts=prompts,
            rounds=rounds,
            deterministic=deterministic,
            instruments=instruments,
        )
```

**`examples/natural_conversation/__init__.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Two speakers on one topic, with or without the instruments that listen to them."""

from .topology import INSTRUMENTS, NaturalConversation

__all__ = ["INSTRUMENTS", "NaturalConversation"]
```

### Content assertions

- `uv run --locked --extra dev --python 3.12 python -c "from examples.natural_conversation import INSTRUMENTS, NaturalConversation; assert len(INSTRUMENTS) == 3"`
- `uv run --locked --extra dev --python 3.12 python -c "from examples.prompts import prompt_environment as p; e = p('examples.natural_conversation', 'examples.conversation'); from substrate.examples import natural_conversation as old; from examples.natural_conversation.topology import TOPIC; assert TOPIC == old._NC_TOPIC; assert e.get_template('speaker.j2').render(speaker=2, topic=TOPIC) == old._NC_THIN.format(n=2, topic=TOPIC)"`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check examples/natural_conversation` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check examples/natural_conversation` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001 examples/natural_conversation` returns 0
- `uv run --locked --extra dev --python 3.12 mypy examples/natural_conversation` returns 0

## observation contract

Card 142 observes both ways of running.

## rules

- 12: the engine is `Conversation`, and the instruments are its package's.
- 14: the old boolean `instruments` becomes the instruments themselves, handed in by the caller.
- 15: the class sets no attribute of its own.

## done criteria

`NaturalConversation(first, second, prompts=..., instruments=INSTRUMENTS)` is a Topology, and its brief is the old one.

## notes

One tuple of instruments serves every run: a Topology is a declaration, and each run makes its own state.

The old instruments were declared non-deterministic in a run on a real model. They call no model, so each is now declared deterministic always; the speakers' Producers carry what the caller states.

The second assertion compares the template with the constants of the old module while both stand, and is not kept as a test.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation is in card 142.
- [x] Two files, one concept.
