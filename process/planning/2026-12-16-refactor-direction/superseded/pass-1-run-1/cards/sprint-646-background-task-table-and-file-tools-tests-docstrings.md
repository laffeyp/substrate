# Sprint 646 — `test_background_task_table.py` and `test_file_tools.py` open with one plain sentence

```yaml
---
id: 646
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `fbddbee4`. No written card before this one changes either file.

## scope

Give `tests/agents/tools/test_background_task_table.py` and `tests/agents/tools/test_file_tools.py`, which have no module docstring, a one-sentence docstring on line 3. The property to check: `ast.get_docstring` of each file returns the sentence below, and both pass.

## prerequisites

- none

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/agents/tools/test_background_task_table.py` (109 lines)
- `tests/agents/tools/test_file_tools.py` (68 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the files above

### Invariants

- `process/signals/current.json` is not modified.
- No code changes; no test is removed or skipped.

## artifact contract

### Files created

- none

### Files modified

- `tests/agents/tools/test_background_task_table.py`
- `tests/agents/tools/test_file_tools.py`

### Steps

1. In `tests/agents/tools/test_background_task_table.py`, after line 2 (`# Copyright (C) 2026 Peter Laffey`) and before line 3 (`from __future__ import annotations`), insert these two lines (the sentence, then a blank line):

```python
"""Tests the bash tool's task table: one table per suite, its folder, and which files it keeps."""

```

   The file is then 111 lines.

2. In `tests/agents/tools/test_file_tools.py`, line 3 is blank and line 4 is `import pytest`. After line 2, insert this one line; the blank line 3 then follows it.

```python
"""Tests the read_file, grep and glob tools: line numbers, offsets, regexes and sorted matches."""
```

   The file is then 69 lines.

### Content assertions

- `sed -n 3p tests/agents/tools/test_background_task_table.py` prints `"""Tests the bash tool's task table: one table per suite, its folder, and which files it keeps."""`.
- `sed -n 3p tests/agents/tools/test_file_tools.py` prints `"""Tests the read_file, grep and glob tools: line numbers, offsets, regexes and sorted matches."""`.
- `test -z "$(sed -n 4p tests/agents/tools/test_background_task_table.py)" && test -z "$(sed -n 4p tests/agents/tools/test_file_tools.py)"` returns 0.
- `test "$(wc -l < tests/agents/tools/test_background_task_table.py | tr -d ' ')" = 111 && test "$(wc -l < tests/agents/tools/test_file_tools.py | tr -d ' ')" = 69` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/agents/tools/test_background_task_table.py tests/agents/tools/test_file_tools.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/agents/tools/test_background_task_table.py tests/agents/tools/test_file_tools.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/tools/test_background_task_table.py tests/agents/tools/test_file_tools.py -q`

No `mypy` command: the files are under `tests/`.

## observation contract

- The pytest command passes as at `fbddbee4` (eight and three tests).
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Each file opens, after its licence header, with the one sentence above, and every command above returns 0.

## notes

- Inventory: `DECK-chunk-2-remaining.md`, group 4, rows G4-35 and G4-36 (no module docstring). Each sentence is under 100 columns (`W505`).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
