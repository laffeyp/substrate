# Sprint 654 — `tests/support/tool_argument_suite.py` and `tests/support/trigger_firings.py` open with one plain sentence

```yaml
---
id: 654
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `fbddbee4`. No written card before this one changes either file.

## scope

Give `tests/support/tool_argument_suite.py` and `tests/support/trigger_firings.py`, two test helper modules with no module docstring, a one-sentence docstring on line 3. The property to check: `ast.get_docstring` of each file returns the sentence below, and the tests that import them pass.

## prerequisites

- none

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/support/tool_argument_suite.py` (27 lines)
- `tests/support/trigger_firings.py` (13 lines)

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

- `tests/support/tool_argument_suite.py`
- `tests/support/trigger_firings.py`

### Steps

1. In `tests/support/tool_argument_suite.py`, after line 2 (`# Copyright (C) 2026 Peter Laffey`) and before line 3 (`from __future__ import annotations`), insert these two lines (the sentence, then a blank line):

```python
"""The file-and-shell tool suite, task table and owner the tool-argument tests run against."""

```

   The file is then 29 lines.

2. In `tests/support/trigger_firings.py`, after line 2 and before line 3 (`from __future__ import annotations`), insert these two lines:

```python
"""Picks out the `TriggerFired` events of one Trigger from a record's events."""

```

   The file is then 15 lines.

### Content assertions

- `sed -n 3p tests/support/tool_argument_suite.py` prints `"""The file-and-shell tool suite, task table and owner the tool-argument tests run against."""`.
- `sed -n 3p tests/support/trigger_firings.py` prints `"""Picks out the `TriggerFired` events of one Trigger from a record's events."""`.
- `test "$(wc -l < tests/support/tool_argument_suite.py | tr -d ' ')" = 29 && test "$(wc -l < tests/support/trigger_firings.py | tr -d ' ')" = 15` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/support/tool_argument_suite.py tests/support/trigger_firings.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/support/tool_argument_suite.py tests/support/trigger_firings.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/tools/test_argument_decode.py tests/agents/tools/test_bash_arguments.py tests/agents/tools/test_edit_and_write_arguments.py tests/agents/tools/test_fetch_and_calculator_arguments.py tests/agents/patterns/test_code_review_join.py tests/examples/code_evolution/test_code_evolution_join.py -q -m "not realmodel"`

No `mypy` command: the files are under `tests/`.

## observation contract

- The pytest command passes as at `fbddbee4`; the first four files import `tool_argument_suite`, the last two `trigger_firings`.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Each file opens, after its licence header, with the one sentence above, and every command above returns 0.

## notes

- Inventory: `DECK-chunk-2-remaining.md`, group 4, rows G4-51 and G4-52 (no module docstring). `OWNER = "test:tool_args_433"` holds a number in a string value, not a docstring; it stays. Each sentence is under 100 columns (`W505`).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
