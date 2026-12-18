---
id: 314
status: pending
phase: 1
pass_kind: docs
---

# Sprint 314 — finish the background-command and task-table tests

## scope

Finish `tests/agents/tools/test_background_commands.py` and `tests/agents/tools/test_background_task_table.py`: each opens with one plain sentence that says what the module tests. No other line changes.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `tests/agents/tools/test_background_commands.py`
- `tests/agents/tools/test_background_task_table.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No test, import or assertion changes.
- Both files stay in their folder.

## artifact contract

### Files created

- none

### Files modified

- `tests/agents/tools/test_background_commands.py`
- `tests/agents/tools/test_background_task_table.py`

### Edits

**`tests/agents/tools/test_background_commands.py`**, lines 3–7. Old:

```
"""UI sprint 103: supervised background commands for the bash tool.

One test per invariant on process/sprints/sprint-103-supervised-background-commands.md. Reference
behaviour: Claude Code's Bash tool (code.claude.com/docs/en/tools-reference, "Background commands").
"""
```

New:

```
"""Tests the background commands of the bash tool: start, read, stop, output cap and ownership."""
```

**`tests/agents/tools/test_background_task_table.py`**, lines 2–3. Old:

```
# Copyright (C) 2026 Peter Laffey
from __future__ import annotations
```

New:

```
# Copyright (C) 2026 Peter Laffey
"""Tests the bash task table: one table per suite, its folder, and the output files it keeps."""

from __future__ import annotations
```

### Content assertions

- `grep -qxF '"""Tests the background commands of the bash tool: start, read, stop, output cap and ownership."""' tests/agents/tools/test_background_commands.py`
- `grep -qxF '"""Tests the bash task table: one table per suite, its folder, and the output files it keeps."""' tests/agents/tools/test_background_task_table.py`
- `python3 -c "import ast,sys; d=[ast.get_docstring(ast.parse(open(p).read())) for p in sys.argv[1:]]; sys.exit(any(x is None or chr(10) in x for x in d))" tests/agents/tools/test_background_commands.py tests/agents/tools/test_background_task_table.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/agents/tools/test_background_commands.py tests/agents/tools/test_background_task_table.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/agents/tools/test_background_commands.py tests/agents/tools/test_background_task_table.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/agents/tools/test_background_commands.py tests/agents/tools/test_background_task_table.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/agents/tools/test_background_commands.py tests/agents/tools/test_background_task_table.py` returns 0

## observation contract

None; the card changes no behavior.

## done criteria

Each module opens with its one sentence, and the checks above exit 0.

## notes

`mypy` covers only `src/substrate`, so it does not run here.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
