# Sprint 267 — finish the pattern tests' helpers

---
id: 267
status: pending
phase: 1
pass_kind: architecture
---

## scope

Open `tests/support/best_of_n_parts.py` and `tests/support/model_call_stubs.py` each with one plain sentence. Neither has a docstring today. No other line changes.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, section "Docstrings (rule 8)"
- `tests/support/best_of_n_parts.py`
- `tests/support/model_call_stubs.py`

## signal contract

### Emits

none — behavior-preserving

### Consumes

- the context files

### Invariants

- No function or class changes.

## artifact contract

### Files created

none

### Files modified

- `tests/support/best_of_n_parts.py`
- `tests/support/model_call_stubs.py`

### Edits

1. `tests/support/best_of_n_parts.py`, lines 2–3. Old:

```python
# Copyright (C) 2026 Peter Laffey
from collections.abc import AsyncIterator
```

New:

```python
# Copyright (C) 2026 Peter Laffey
"""Scripted draft and validate bodies, and the best-of-N topology the pattern tests run."""

from collections.abc import AsyncIterator
```

2. `tests/support/model_call_stubs.py`, lines 2–3. Old:

```python
# Copyright (C) 2026 Peter Laffey
from __future__ import annotations
```

New:

```python
# Copyright (C) 2026 Peter Laffey
"""Stub model Responders that raise or answer one text, and a helper that drains a body."""

from __future__ import annotations
```

### Content assertions

Each line exits 0.

```sh
grep -Fxq '"""Scripted draft and validate bodies, and the best-of-N topology the pattern tests run."""' tests/support/best_of_n_parts.py
grep -Fxq '"""Stub model Responders that raise or answer one text, and a helper that drains a body."""' tests/support/model_call_stubs.py
```

### Command exit codes

Each line exits 0.

```sh
uv run --locked --extra dev --python 3.12 ruff check tests/support/best_of_n_parts.py tests/support/model_call_stubs.py
uv run --locked --extra dev --python 3.12 ruff format --check tests/support/best_of_n_parts.py tests/support/model_call_stubs.py
uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/support/best_of_n_parts.py tests/support/model_call_stubs.py
uv run --locked --extra dev --python 3.12 pytest tests/agents/patterns/test_best_of_n.py tests/agents/patterns/test_best_of_n_join.py tests/agents/patterns/test_coding_flow_drafter_failure.py
```

## done criteria

Each file opens with its sentence, and the three test files that import them pass.

## notes

None.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] No signal tag is named.
- [x] Assertions and commands run as written.
- [x] Not a functional or observation card; no observation contract is needed.
- [x] At most two files, one concept.
