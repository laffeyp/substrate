---
id: 102
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 102 — the events of a conversation have their module

## scope

The package `examples/conversation/` is created with `events.py`, which holds `Turn`, `Converged` and the View of every Turn so far. The engine and its instruments both read them, so they stand in a module that imports neither.

## prerequisites

- 006 (creates the package `examples/`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "The examples"
- `src/substrate/examples/conversation/engine.py`
- `src/substrate/view/standard.py`, `kind_buffer`

## signal contract

### Emits

- none; the module declares two application events, which the engine of card 109 emits

### Consumes

- the files under `context_files`

### Invariants

- The fields of `Turn` and `Converged` are those of the old engine.

## artifact contract

### Files created

- `examples/conversation/events.py`
- `examples/conversation/__init__.py`

### Files modified

- none

### Edits

**`examples/conversation/events.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The events of a conversation, and the View of its Turns that the engine and instruments read."""

from __future__ import annotations

from msgspec import Struct

from substrate import kind_buffer


class Turn(Struct, frozen=True):
    speaker: int
    text: str
    round: int


class Converged(Struct, frozen=True):
    by: int


TRANSCRIPT = kind_buffer(Turn)
```

**`examples/conversation/__init__.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The turn-based conversation that four of the examples configure."""

from .events import Converged, Turn

__all__ = ["Converged", "Turn"]
```

### Content assertions

- `uv run --locked --extra dev --python 3.12 python -c "from examples.conversation import Converged, Turn"`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check examples/conversation` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check examples/conversation` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001 examples/conversation` returns 0
- `uv run --locked --extra dev --python 3.12 mypy examples/conversation` returns 0

## observation contract

Card 114 observes both events in the record of a conversation.

## rules

- 11: what a Turn is, is stated once, below everything that reads it.
- 12: `kind_buffer` takes the place of a View built by hand over `KindBuffer`, and gives typed Turns.
- 16: each event is a frozen Struct.

## done criteria

The engine and the instruments can import a Turn and the transcript without importing each other.

## notes

`TRANSCRIPT` takes its standard name, `kind-buffer-turn`, where the old View was pinned to `transcript`. The new records show it.

The View is beside the event it folds because `topology.py` imports the instruments and two modules that import each other make a cycle. It is not on the package's face: no code outside the package reads it.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation is in a later card.
- [x] Two files, one concept.
