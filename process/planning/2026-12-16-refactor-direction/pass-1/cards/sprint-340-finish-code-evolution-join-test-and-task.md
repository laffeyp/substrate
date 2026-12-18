# Sprint 340 — finish `test_code_evolution_join.py` and `code_evolution_task.py`

---
id: 340
status: pending
phase: 1
pass_kind: architecture
---

## scope

`tests/examples/code_evolution/test_code_evolution_join.py` and `tests/examples/code_evolution_task.py` each open with one sentence saying what the module holds, with no sprint number.

## prerequisites

- none

## context_files

- `tests/examples/code_evolution/test_code_evolution_join.py`
- `tests/examples/code_evolution_task.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the two files above

### Invariants

- No test or assertion changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/examples/code_evolution/test_code_evolution_join.py`
- `tests/examples/code_evolution_task.py`

### Edits

`tests/examples/code_evolution/test_code_evolution_join.py`, lines 3–7, old:

```python
"""Sprint 450 — code_evolution builds its fan-in with `Join`.

Observation: the breeder fires once per generation at that generation's nth fitness, with the items
the inline arithmetic gave it.
"""
```

New:

```python
"""Tests that the code evolution breeder fires once per generation, after its n Fitness events."""
```

`tests/examples/code_evolution_task.py`, lines 2–3, old:

```python
# Copyright (C) 2026 Peter Laffey
from substrate.topologies.coding_flow.task import CodingTask
```

New:

```python
# Copyright (C) 2026 Peter Laffey
"""Defines the coding task and the genome that the code evolution tests share."""

from substrate.topologies.coding_flow.task import CodingTask
```

### Content assertions

- `grep -qxF '"""Tests that the code evolution breeder fires once per generation, after its n Fitness events."""' tests/examples/code_evolution/test_code_evolution_join.py` returns 0
- `grep -qxF '"""Defines the coding task and the genome that the code evolution tests share."""' tests/examples/code_evolution_task.py` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/examples/code_evolution/test_code_evolution_join.py tests/examples/code_evolution_task.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/examples/code_evolution/test_code_evolution_join.py tests/examples/code_evolution_task.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/examples/code_evolution/test_code_evolution_join.py tests/examples/code_evolution_task.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/code_evolution/test_code_evolution_join.py tests/examples/test_code_evolution_declared.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

Both files open with their sentence and the two tests that import the task pass.

## notes

`tests/examples/test_code_evolution_declared.py` is the other importer of `code_evolution_task.py`; card 341 changes its docstring.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
