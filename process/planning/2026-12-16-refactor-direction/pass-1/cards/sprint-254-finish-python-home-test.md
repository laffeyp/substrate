# Sprint 254 — finish the Python-home test and its helper

---
id: 254
status: pending
phase: 1
pass_kind: architecture
---

## scope

Open `tests/command_line/test_python_home.py` and its helper `tests/support/python_home.py` each with one plain sentence. The test's docstring cites a sprint; the helper has none. No other line changes.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, section "Docstrings (rule 8)"
- `tests/command_line/test_python_home.py`
- `tests/support/python_home.py`

## signal contract

### Emits

none — behavior-preserving

### Consumes

- the context files

### Invariants

- No test is added, removed, skipped or weakened.

## artifact contract

### Files created

none

### Files modified

- `tests/command_line/test_python_home.py`
- `tests/support/python_home.py`

### Edits

1. `tests/command_line/test_python_home.py`, lines 3–6. Old:

```python
"""UI sprint 177: the app's Python home stays with the app. In the packaged app the server starts
with PYTHONHOME pointing into the bundle; a user's `python3` run with it died with "Failed to import
encodings module". After `release_python_home`, a session's bash gets no
PYTHONHOME, and the coding gate, which runs the app's own interpreter, gets it back."""
```

New:

```python
"""Tests that a released Python home leaves PYTHONHOME unset and the app interpreter keeps it."""
```

2. `tests/support/python_home.py`, lines 2–3. Old:

```python
# Copyright (C) 2026 Peter Laffey
from __future__ import annotations
```

New:

```python
# Copyright (C) 2026 Peter Laffey
"""Sets a bundled app's `PYTHONHOME` and releases it, for the Python-home tests."""

from __future__ import annotations
```

### Content assertions

Each line exits 0.

```sh
grep -Fxq '"""Tests that a released Python home leaves PYTHONHOME unset and the app interpreter keeps it."""' tests/command_line/test_python_home.py
grep -Fq '`PYTHONHOME` and releases it, for the Python-home tests."""' tests/support/python_home.py
sh -c '! grep -q "sprint 177" tests/command_line/test_python_home.py'
```

### Command exit codes

Each line exits 0.

```sh
uv run --locked --extra dev --python 3.12 ruff check tests/command_line/test_python_home.py tests/support/python_home.py
uv run --locked --extra dev --python 3.12 ruff format --check tests/command_line/test_python_home.py tests/support/python_home.py
uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/command_line/test_python_home.py tests/support/python_home.py
uv run --locked --extra dev --python 3.12 pytest tests/command_line/test_python_home.py tests/agents/patterns/test_coding_gate_python_home.py tests/agents/tools/test_bash_environment.py
```

## done criteria

Each file opens with its one-line sentence, and the three test files that use the helper pass.

## notes

`tests/conftest.py` imports the helper inside its `released` fixture; that import does not change.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] No signal tag is named.
- [x] Assertions and commands run as written.
- [x] Not a functional or observation card; no observation contract is needed.
- [x] At most two files, one concept.
