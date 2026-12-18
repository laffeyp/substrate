---
id: 180
status: pending
phase: 1
pass_kind: docs
---

# Sprint 180 — finish background_task_start and claude_harness_lines

## scope

Finish `src/substrate/testing_support/background_task_start.py` and `src/substrate/testing_support/claude_harness_lines.py`: each opens with one plain sentence that says what the module holds. No other line changes.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `src/substrate/testing_support/background_task_start.py`
- `src/substrate/testing_support/claude_harness_lines.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No code line changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/testing_support/background_task_start.py`
- `src/substrate/testing_support/claude_harness_lines.py`

### Edits

**`src/substrate/testing_support/background_task_start.py`**, lines 2–3. Old:

```
# Copyright (C) 2026 Peter Laffey
from __future__ import annotations
```

New:

```
# Copyright (C) 2026 Peter Laffey
"""Starts a shell command in the background through a suite's bash tool, for tests."""

from __future__ import annotations
```

**`src/substrate/testing_support/claude_harness_lines.py`**, lines 2–3. Old:

```
# Copyright (C) 2026 Peter Laffey
from __future__ import annotations
```

New:

```
# Copyright (C) 2026 Peter Laffey
"""A scripted Claude harness stream, as JSON lines, and the texts it carries, for parser tests."""

from __future__ import annotations
```

### Content assertions

- `grep -qxF "\"\"\"Starts a shell command in the background through a suite's bash tool, for tests.\"\"\"" src/substrate/testing_support/background_task_start.py`
- `grep -qxF '"""A scripted Claude harness stream, as JSON lines, and the texts it carries, for parser tests."""' src/substrate/testing_support/claude_harness_lines.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/testing_support/background_task_start.py src/substrate/testing_support/claude_harness_lines.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/testing_support/background_task_start.py src/substrate/testing_support/claude_harness_lines.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/testing_support/background_task_start.py src/substrate/testing_support/claude_harness_lines.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/testing_support/background_task_start.py src/substrate/testing_support/claude_harness_lines.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "testing_support/background_task_start.py or testing_support/claude_harness_lines.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/agents/tools/test_background_task_table.py tests/agents/models/test_stream_parsers_reasoning.py` returns 0

## observation contract

None; the card changes no behavior.

## done criteria

Each module opens with its one sentence, and the checks above exit 0.

## notes

None.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
