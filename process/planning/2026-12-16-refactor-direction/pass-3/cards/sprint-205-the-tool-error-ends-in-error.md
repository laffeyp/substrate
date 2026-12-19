---
id: 205
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 205 — `ToolCancelled` becomes `ToolCancelledError`

## scope

In `tools/exceptions.py`, `ToolCancelled` becomes `ToolCancelledError`, and the old name stays as an alias of it. A new test file, `tests/tools/test_exceptions.py`, shows that the old name still catches the error.

## prerequisites

- none

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/PLAN-2026-12-16-refactor-direction-r4.md`, "The code inside the files", pass 3
- `src/substrate/tools/exceptions.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `ToolCancelled` can still be imported from `substrate.tools.exceptions`, `substrate.tools.tool` and `substrate.tools`.

## artifact contract

### Files created

- `tests/tools/test_exceptions.py`

### Files modified

- `src/substrate/tools/exceptions.py`

### Edits

**`src/substrate/tools/exceptions.py`**, lines 3–7, the rest of the file. Old:

```python
"""Defines the error a cancelled tool raises."""


class ToolCancelled(Exception):
    pass
```

New:

```python
"""The error a cancelled tool raises; its name without `Error` is a deprecated alias."""


class ToolCancelledError(Exception):
    pass


ToolCancelled = ToolCancelledError
```

**`tests/tools/test_exceptions.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that the old name of the cancelled tool's error still catches it."""

import pytest

from substrate.tools.exceptions import ToolCancelled, ToolCancelledError


def test_the_old_name_still_catches_a_cancelled_tool():
    with pytest.raises(ToolCancelled, match="cancelled"):
        raise ToolCancelledError("cancelled")
```

### Content assertions

- `uv run --locked --extra dev --python 3.12 ruff check --isolated --target-version py312 --select N818 src/substrate/tools/exceptions.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/tools/exceptions.py tests/tools/test_exceptions.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/tools/exceptions.py tests/tools/test_exceptions.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/tools/test_exceptions.py tests/tools/test_walking_tools_bounded.py tests/test_structure.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 6: an error class name ends in `Error`.
- 12: the alias is Python's own, as in card 201.
- 21: the test raises the new name and catches the old one.

## done criteria

The class ends in `Error`, and the old name is the same class.

## notes

The error is raised in a worker thread after its call was cancelled, so its text reaches no record: `tool_runner.py` passes the cancellation on and drops the thread's outcome.

`tools/tool.py:13` gives the old name to code that imports it from there. It needs no change and goes with the alias in pass 6.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
