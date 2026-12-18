# Sprint 652 — `tests/support/best_of_n_parts.py` and `tests/support/host_tools.py` open with one plain sentence

```yaml
---
id: 652
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `fbddbee4`. No written card before this one changes either file.

## scope

Give `tests/support/best_of_n_parts.py` and `tests/support/host_tools.py`, two test helper modules with no module docstring, a one-sentence docstring on line 3. The property to check: `ast.get_docstring` of each file returns the sentence below, and the tests that import them pass.

## prerequisites

- none

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/support/best_of_n_parts.py` (66 lines)
- `tests/support/host_tools.py` (11 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the files above

### Invariants

- `process/signals/current.json` is not modified.
- No code changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/support/best_of_n_parts.py`
- `tests/support/host_tools.py`

### Steps

1. In `tests/support/best_of_n_parts.py`, after line 2 (`# Copyright (C) 2026 Peter Laffey`) and before line 3 (`from collections.abc import AsyncIterator`), insert these two lines (the sentence, then a blank line):

```python
"""Scripted draft and validate bodies, and the best-of-N topology the pattern tests run."""

```

   The file is then 68 lines.

2. In `tests/support/host_tools.py`, after line 2 and before line 3 (`from __future__ import annotations`), insert these two lines:

```python
"""A pytest mark that skips a test where the macOS `sips` tool is absent."""

```

   The file is then 13 lines.

### Content assertions

- `sed -n 3p tests/support/best_of_n_parts.py` prints `"""Scripted draft and validate bodies, and the best-of-N topology the pattern tests run."""`.
- `sed -n 3p tests/support/host_tools.py` prints `"""A pytest mark that skips a test where the macOS `sips` tool is absent."""`.
- `test "$(wc -l < tests/support/best_of_n_parts.py | tr -d ' ')" = 68 && test "$(wc -l < tests/support/host_tools.py | tr -d ' ')" = 13` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/support/best_of_n_parts.py tests/support/host_tools.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/support/best_of_n_parts.py tests/support/host_tools.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/patterns/test_best_of_n.py tests/agents/patterns/test_best_of_n_join.py tests/agents/tool_loop/test_tool_output_caps.py tests/agents/tools/test_read_tool_arguments.py -q`

No `mypy` command: the files are under `tests/`.

## observation contract

- The pytest command passes as at `fbddbee4`; the first two files import `best_of_n_parts`, the other two `host_tools` (tests marked `requires_sips` skip where `sips` is absent, as before).
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Each file opens, after its licence header, with the one sentence above, and every command above returns 0.

## notes

- Inventory: `DECK-chunk-2-remaining.md`, group 4, rows G4-47 and G4-48 (no module docstring). Card 645 changes `test_tool_output_caps.py` too; this card only runs it. Each sentence is under 100 columns (`W505`).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
