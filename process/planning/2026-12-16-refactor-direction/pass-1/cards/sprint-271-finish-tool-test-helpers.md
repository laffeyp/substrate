# Sprint 271 — finish the tool tests' helpers

---
id: 271
status: pending
phase: 1
pass_kind: architecture
---

## scope

Open `tests/support/tool_argument_suite.py` and `tests/support/tool_bytes.py` each with one plain sentence. The first has no docstring; the second cites a sprint. No other line changes.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, section "Docstrings (rule 8)"
- `tests/support/tool_argument_suite.py`
- `tests/support/tool_bytes.py`

## signal contract

### Emits

none — behavior-preserving

### Consumes

- the context files

### Invariants

- `TASKS`, `OWNER`, `file_and_shell_tools` and `GOLDEN_SCHEMAS` do not change.

## artifact contract

### Files created

none

### Files modified

- `tests/support/tool_argument_suite.py`
- `tests/support/tool_bytes.py`

### Edits

1. `tests/support/tool_argument_suite.py`, lines 2–3. Old:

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

2. `tests/support/tool_bytes.py`, line 3. Old:

```python
"""Where the tool-schema fixture of sprint 437 lies, for the tests that compare schemas with it."""
```

New:

```python
"""Names the tool-schema fixture file that the tool tests compare schemas with."""
```

### Content assertions

Each line exits 0.

```sh
grep -Fxq '"""The file-and-shell tool suite, task table and owner the tool-argument tests run against."""' tests/support/tool_argument_suite.py
grep -Fxq '"""Names the tool-schema fixture file that the tool tests compare schemas with."""' tests/support/tool_bytes.py
```

### Command exit codes

Each line exits 0.

```sh
uv run --locked --extra dev --python 3.12 ruff check tests/support/tool_argument_suite.py tests/support/tool_bytes.py
uv run --locked --extra dev --python 3.12 ruff format --check tests/support/tool_argument_suite.py tests/support/tool_bytes.py
uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/support/tool_argument_suite.py tests/support/tool_bytes.py
uv run --locked --extra dev --python 3.12 pytest tests/agents/tools/test_argument_decode.py tests/agents/tools/test_bash_arguments.py tests/agents/tools/test_edit_and_write_arguments.py tests/agents/tools/test_fetch_and_calculator_arguments.py tests/agents/tools/test_read_tool_arguments.py tests/agents/tools/test_tool_schemas.py
```

## done criteria

Each file opens with its sentence, and the six test files that import them pass.

## notes

The fixture is `tests/fixtures/tool_schemas_437.json`; its name does not change.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] No signal tag is named.
- [x] Assertions and commands run as written.
- [x] Not a functional or observation card; no observation contract is needed.
- [x] At most two files, one concept.
