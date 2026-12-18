# Sprint 271 — finish `tests/support/tool_argument_suite.py`

---
id: 271
status: pending
phase: 1
pass_kind: architecture
---

## scope

Open `tests/support/tool_argument_suite.py` with one plain sentence. It has no docstring today. No other line changes.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, section "Docstrings (rule 8)"
- `tests/support/tool_argument_suite.py`

## signal contract

### Emits

none — behavior-preserving

### Consumes

- the context files

### Invariants

- `TASKS`, `OWNER` and `file_and_shell_tools` do not change.

## artifact contract

### Files created

none

### Files modified

- `tests/support/tool_argument_suite.py`

### Edits

`tests/support/tool_argument_suite.py`, lines 2–3. Old:

```python
# Copyright (C) 2026 Peter Laffey
from __future__ import annotations
```

New:

```python
# Copyright (C) 2026 Peter Laffey
"""The file-and-shell tool suite, task table and owner the tool-argument tests run against."""

from __future__ import annotations
```

### Content assertions

Each line exits 0.

```sh
grep -Fxq '"""The file-and-shell tool suite, task table and owner the tool-argument tests run against."""' tests/support/tool_argument_suite.py
```

### Command exit codes

Each line exits 0.

```sh
uv run --locked --extra dev --python 3.12 ruff check tests/support/tool_argument_suite.py
uv run --locked --extra dev --python 3.12 ruff format --check tests/support/tool_argument_suite.py
uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/support/tool_argument_suite.py
uv run --locked --extra dev --python 3.12 pytest tests/agents/tools/test_argument_decode.py tests/agents/tools/test_bash_arguments.py tests/agents/tools/test_edit_and_write_arguments.py tests/agents/tools/test_fetch_and_calculator_arguments.py
```

## done criteria

The file opens with its sentence, and the four test files that import it pass.

## notes

Card 275 renames `tests/support/tool_bytes.py` and gives it its sentence.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] No signal tag is named.
- [x] Assertions and commands run as written.
- [x] Not a functional or observation card; no observation contract is needed.
- [x] At most two files, one concept.
