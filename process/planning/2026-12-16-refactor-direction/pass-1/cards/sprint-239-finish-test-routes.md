# Sprint 239 — finish `tests/kernel/test_routes.py`

---
id: 239
status: pending
phase: 1
pass_kind: docs
---

## scope

`tests/kernel/test_routes.py` opens with one sentence saying what it tests, with no decision number.

## prerequisites

- none

## context_files

- `tests/kernel/test_routes.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- `tests/kernel/test_routes.py`

### Invariants

- No line below the module docstring changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/kernel/test_routes.py`

### Edits

Line 3, old:

```python
"""Routes + same-cycle staging (kernel Decision #8) and the unsealable-input path."""
```

New:

```python
"""Tests that a Trigger reads a Route value in the same cycle, and that a bad input is recorded."""
```

### Content assertions

- `grep -qxF '"""Tests that a Trigger reads a Route value in the same cycle, and that a bad input is recorded."""' tests/kernel/test_routes.py` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/kernel/test_routes.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/kernel/test_routes.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/kernel/test_routes.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/kernel/test_routes.py` returns 0

## observation contract

Not required: `pass_kind: docs`.

## done criteria

The file opens with its sentence and its tests pass.

## notes

Line 17 imports from `substrate.route`, a path the form keeps through `route/__init__.py`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
