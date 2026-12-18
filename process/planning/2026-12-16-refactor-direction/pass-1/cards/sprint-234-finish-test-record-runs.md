# Sprint 234 — finish `tests/kernel/test_record_runs.py`

---
id: 234
status: pending
phase: 1
pass_kind: docs
---

## scope

`tests/kernel/test_record_runs.py` gains a module docstring: one sentence saying what it tests.

## prerequisites

- none

## context_files

- `tests/kernel/test_record_runs.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- `tests/kernel/test_record_runs.py`

### Invariants

- No line of code changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/kernel/test_record_runs.py`

### Edits

Lines 1–4, old:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey

from __future__ import annotations
```

New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that a follower attached before the first run gets every frame of every run."""

from __future__ import annotations
```

### Content assertions

- `grep -qxF '"""Tests that a follower attached before the first run gets every frame of every run."""' tests/kernel/test_record_runs.py` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/kernel/test_record_runs.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/kernel/test_record_runs.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/kernel/test_record_runs.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/kernel/test_record_runs.py` returns 0

## observation contract

Not required: `pass_kind: docs`.

## done criteria

The file opens with its sentence and its test passes.

## notes

The file imports nothing from `substrate._support`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
