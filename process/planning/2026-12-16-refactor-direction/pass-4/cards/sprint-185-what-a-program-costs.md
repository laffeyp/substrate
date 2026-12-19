---
id: 185
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 185 — what a program of code evolution costs

## scope

The package `examples/code_evolution/` is created with `cost.py`, whose one function counts the nodes of a program's syntax trees. A program that cannot be measured has no cost, where the old module gave it 1,000,000,000.

## prerequisites

- 006 (creates `examples/`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "The examples"
- `src/substrate/examples/code_evolution.py`, lines 32 and 67–75

## signal contract

### Emits

- none; the function runs no Topology

### Consumes

- the files under `context_files`

### Invariants

- The old module is unchanged and works.
- A program that could be measured costs what it did.

## artifact contract

### Files created

- `examples/code_evolution/__init__.py`
- `examples/code_evolution/cost.py`

### Files modified

- none

### Edits

**`examples/code_evolution/__init__.py`**, as this card leaves it; card 188 writes its final form:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Code evolution: a model improves a program over generations, and a gate and a cost judge it."""

from .cost import syntax_cost

__all__ = ["syntax_cost"]
```

**`examples/code_evolution/cost.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The cost of a program: the number of nodes in the syntax trees of its Python files."""

from __future__ import annotations

import ast
from collections.abc import Mapping


def syntax_cost(files: Mapping[str, str]) -> int | None:
    try:
        trees = [ast.parse(text) for path, text in files.items() if path.endswith(".py")]
    except SyntaxError:
        return None
    return sum(1 for tree in trees for _ in ast.walk(tree)) or None
```

### Content assertions

- `uv run --locked --extra dev --python 3.12 python -c "from examples.code_evolution.cost import syntax_cost; assert syntax_cost({'a.py': 'x = 1'}) and syntax_cost({}) is None"`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check examples/code_evolution` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check examples/code_evolution` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001 examples/code_evolution` returns 0
- `uv run --locked --extra dev --python 3.12 mypy examples/code_evolution` returns 0

## observation contract

Card 186 observes the function.

## rules

- 11: how a program is measured is one decision, in a module of its own.
- 12: `ast.walk` and `ast.parse`.
- 16: no cost is `None`, a type the checker holds every use to, and not a number that stands for none.
- 19: the one error caught is the one that means the program cannot be measured.

## done criteria

The function gives the old cost, or `None`.

## notes

The form lets a `topology.py` that holds more than one decision be cut into modules the deck names. `code_evolution.py` held three: the cost, the selection and the Topology. They are `cost.py`, `selection.py` and `topology.py`.

A package must have an `__init__.py` that states its names, so the face names the cost until the class exists.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation is in the next card.
- [x] Two files, one concept.
