# Sprint 160 — `examples/tool_loop/` becomes a package that states its names

---
id: 160
status: pending
phase: 1
pass_kind: architecture
---

## scope

Create `src/substrate/examples/tool_loop/__init__.py`, which imports the four public names of `calculator.py` and lists them in `__all__`. The property to check: ruff reports no `INP001` on `calculator.py`.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, section "Package faces (rule 5)"
- `src/substrate/examples/tool_loop/calculator.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- `from substrate.examples.tool_loop import calculator` still gives the module (`tests/support/tool_loop.py:11`).
- `src/substrate/examples/tool_loop/records/` is untouched.

## artifact contract

### Files created

- `src/substrate/examples/tool_loop/__init__.py`, whole content:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Exports the calculator example: its two model steps, its walkthrough model and its task."""

from substrate.examples.tool_loop.calculator import (
    WALKTHROUGH_MODEL,
    WALKTHROUGH_TASK,
    model_step,
    walkthrough_model_step,
)

__all__ = [
    "WALKTHROUGH_MODEL",
    "WALKTHROUGH_TASK",
    "model_step",
    "walkthrough_model_step",
]
```

### Files modified

- none

### Content assertions

- `uv run --locked --extra dev --python 3.12 python -c "import substrate.examples.tool_loop as p; assert len(p.__all__) == 4; [getattr(p, n) for n in p.__all__]; assert p.calculator.model_step is p.model_step"`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/examples/tool_loop/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/examples/tool_loop/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/examples/tool_loop/__init__.py src/substrate/examples/tool_loop/calculator.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/examples/tool_loop/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 lint-imports` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "examples/tool_loop"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/agents/tool_loop/test_tool_loop.py tests/agents/tool_loop/test_tool_loop_declared.py` returns 0

## done criteria

The folder is a package that states its names, and the tool-loop tests pass.

## notes

`lint-imports` runs here because the import graph skips a folder without an `__init__.py`: this card brings `calculator.py` into the graph for the first time. `calculator.py` itself imports `substrate.testing_support.calculator`; the contract "production code imports no test support" does not list `substrate.examples` as a source.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] `Emits` invents no tag.
- [x] The artifact contract is gradable.
- [x] No observation contract needed: behavior-preserving.
- [x] At most two files, one concept.
