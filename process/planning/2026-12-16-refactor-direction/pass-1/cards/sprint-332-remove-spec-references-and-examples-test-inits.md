# Sprint 332 — remove the empty `__init__.py` of `tests/examples/spec_references/` and `tests/examples/`

---
id: 332
status: pending
phase: 1
pass_kind: architecture
---

## scope

`tests/examples/spec_references/__init__.py` and `tests/examples/__init__.py` hold only a licence header, so they are removed, and the tests under `tests/examples/` still collect and pass.

## prerequisites

- 331

## context_files

- `tests/examples/spec_references/__init__.py`
- `tests/examples/__init__.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the two files above

### Invariants

- Every test under `tests/examples/` is collected as before.

## artifact contract

### Files created

- none

### Files modified

- `tests/examples/spec_references/__init__.py` (removed)
- `tests/examples/__init__.py` (removed)

### Edits

Each file is these two lines, 1–2, and nothing else:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
```

Remove both files with `git rm tests/examples/spec_references/__init__.py tests/examples/__init__.py`.

### Content assertions

- `test ! -e tests/examples/spec_references/__init__.py` returns 0
- `test ! -e tests/examples/__init__.py` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/examples` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/examples` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples -m "not realmodel"` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

Both files are gone and the tests under `tests/examples/` pass.

## notes

`tests/examples/code_evolution/test_code_evolution_join.py` and `tests/examples/test_code_evolution_declared.py` import `tests.examples.code_evolution_task`. With no `__init__.py`, `tests.examples` is a namespace package under `tests`, which is one already. No two test files in the repository share a basename, which pytest requires of test folders without `__init__.py`.

`-m "not realmodel"` leaves out the tests of `tests/examples/test_real_model_demos.py`, which call live Ollama models; pytest still imports that file to collect it.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
