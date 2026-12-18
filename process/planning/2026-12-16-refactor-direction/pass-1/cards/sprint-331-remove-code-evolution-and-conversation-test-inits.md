# Sprint 331 — remove the empty `__init__.py` of `tests/examples/code_evolution/` and `tests/examples/conversation/`

---
id: 331
status: pending
phase: 1
pass_kind: architecture
---

## scope

`tests/examples/code_evolution/__init__.py` and `tests/examples/conversation/__init__.py` hold only a licence header, so they are removed, and the tests in both folders still collect and pass.

## prerequisites

- none

## context_files

- `tests/examples/code_evolution/__init__.py`
- `tests/examples/conversation/__init__.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the two files above

### Invariants

- Every test in the two folders is collected and passes as before.

## artifact contract

### Files created

- none

### Files modified

- `tests/examples/code_evolution/__init__.py` (removed)
- `tests/examples/conversation/__init__.py` (removed)

### Edits

Each file is these two lines, 1–2, and nothing else:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
```

Remove both files with `git rm tests/examples/code_evolution/__init__.py tests/examples/conversation/__init__.py`.

### Content assertions

- `test ! -e tests/examples/code_evolution/__init__.py` returns 0
- `test ! -e tests/examples/conversation/__init__.py` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/examples/code_evolution tests/examples/conversation` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/examples/code_evolution tests/examples/conversation` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/code_evolution tests/examples/conversation` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

Both files are gone and the tests of both folders pass.

## notes

`tests/examples/code_evolution/test_code_evolution_join.py` imports `tests.examples.code_evolution_task` and `tests.support.trigger_firings`. `tests/` has no `__init__.py`, so `tests` is already a namespace package, found because `pythonpath = ["."]` in `pyproject.toml` puts the repository root on `sys.path`. No module under `tests/` imports anything from the two folders.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
