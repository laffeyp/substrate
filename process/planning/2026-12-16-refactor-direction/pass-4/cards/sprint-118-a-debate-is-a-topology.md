---
id: 118
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 118 — a debate is a named Topology

## scope

`examples/debate/topology.py` is created. `Debate(Conversation)` takes a Responder for each side, the prompts, the topic and the rounds. `examples/debate/__init__.py` gives the class.

## prerequisites

- 109 (creates `Conversation`)
- 116, 117 (create the prompts of the two sides)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "The examples"
- `src/substrate/examples/debate.py`
- `examples/conversation/topology.py`, as card 109 creates it

## signal contract

### Emits

- `Turn`, as card 102 declares it; no tag of the locked vocabulary is added

### Consumes

- the files under `context_files`

### Invariants

- The PRO side speaks first, and three rounds are the default, as before.

## artifact contract

### Files created

- `examples/debate/topology.py`
- `examples/debate/__init__.py`

### Files modified

- none

### Edits

**`examples/debate/topology.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""A debate, in which two speakers argue the opposite sides of one claim."""

from __future__ import annotations

from jinja2 import Environment

from examples.conversation import Conversation, Speaker
from substrate.models.model_call import Responder

TOPIC = "Open-source AI development is, on net, safer than closed development."
ROUNDS = 3


class Debate(Conversation):
    def __init__(
        self,
        pro: Responder,
        con: Responder,
        *,
        prompts: Environment,
        topic: str = TOPIC,
        rounds: int = ROUNDS,
        deterministic: bool = False,
    ) -> None:
        super().__init__(
            [
                Speaker(pro, system=prompts.get_template("pro.j2").render(topic=topic)),
                Speaker(con, system=prompts.get_template("con.j2").render(topic=topic)),
            ],
            prompts=prompts,
            rounds=rounds,
            deterministic=deterministic,
        )
```

**`examples/debate/__init__.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The debate, in which two speakers argue the opposite sides of one claim."""

from .topology import Debate

__all__ = ["Debate"]
```

### Content assertions

- `uv run --locked --extra dev --python 3.12 python -c "from examples.debate import Debate"`
- `uv run --locked --extra dev --python 3.12 python -c "from examples.prompts import prompt_environment as p; e = p('examples.debate', 'examples.conversation'); from substrate.examples import debate as old; from examples.debate.topology import TOPIC; assert e.get_template('pro.j2').render(topic=TOPIC) == old._DEBATE_PRO_SYS; assert e.get_template('con.j2').render(topic=TOPIC) == old._DEBATE_CON_SYS"`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check examples/debate` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check examples/debate` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001 examples/debate` returns 0
- `uv run --locked --extra dev --python 3.12 mypy examples/debate` returns 0

## observation contract

Card 121 observes the debate.

## rules

- 12: the engine is `Conversation`; the class adds its two sides and nothing else.
- 14: no flag chooses between a model and a stand-in; the caller hands over the Responders.
- 15: a debate is a conversation, so it inherits, and it sets no attribute of its own.
- 17: the parameters are named for the sides they speak for.

## done criteria

`Debate(pro, con, prompts=...)` is a Topology, and its two system prompts are the old ones.

## notes

The second assertion compares the templates with the constants of the old module while both stand. It is run from this card and is not kept as a test, because the closing group removes the old module.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation is in card 121.
- [x] Two files, one concept.
