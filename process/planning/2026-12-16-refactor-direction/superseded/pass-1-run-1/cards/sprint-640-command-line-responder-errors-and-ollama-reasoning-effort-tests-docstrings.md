# Sprint 640 — `test_command_line_responder_errors.py` and `test_ollama_reasoning_effort.py` open with one plain sentence

```yaml
---
id: 640
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `fbddbee4` as cards 506 (lines 10–11 of the first file) and 509 (lines 8–9 of the second) leave them; each changes import lines only and keeps the file's length.

## scope

Give `tests/agents/models/test_command_line_responder_errors.py` and `tests/agents/models/test_ollama_reasoning_effort.py`, which have no module docstring, a one-sentence docstring on line 3. The property to check: `ast.get_docstring` of each file returns the sentence below, and both pass.

## prerequisites

- 506, 509

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/agents/models/test_command_line_responder_errors.py` (31 lines)
- `tests/agents/models/test_ollama_reasoning_effort.py` (66 lines)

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

- `tests/agents/models/test_command_line_responder_errors.py`
- `tests/agents/models/test_ollama_reasoning_effort.py`

### Steps

1. In `tests/agents/models/test_command_line_responder_errors.py`, after line 2 (`# Copyright (C) 2026 Peter Laffey`) and before line 3 (`from __future__ import annotations`), insert these two lines (the sentence, then a blank line):

```python
"""Tests that a command-line Responder's error names a missing working folder or program."""

```

   The file is then 33 lines.

2. In `tests/agents/models/test_ollama_reasoning_effort.py`, line 3 is blank and line 4 is `from __future__ import annotations`. After line 2, insert this one line; the blank line 3 then follows it.

```python
"""Tests how an Ollama Responder's reasoning effort maps to the request's `think` field."""
```

   The file is then 67 lines.

### Content assertions

- `sed -n 3p tests/agents/models/test_command_line_responder_errors.py` prints `"""Tests that a command-line Responder's error names a missing working folder or program."""`.
- `sed -n 3p tests/agents/models/test_ollama_reasoning_effort.py` prints `"""Tests how an Ollama Responder's reasoning effort maps to the request's `think` field."""`.
- `test -z "$(sed -n 4p tests/agents/models/test_command_line_responder_errors.py)" && test -z "$(sed -n 4p tests/agents/models/test_ollama_reasoning_effort.py)"` returns 0.
- `test "$(wc -l < tests/agents/models/test_command_line_responder_errors.py | tr -d ' ')" = 33 && test "$(wc -l < tests/agents/models/test_ollama_reasoning_effort.py | tr -d ' ')" = 67` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/agents/models/test_command_line_responder_errors.py tests/agents/models/test_ollama_reasoning_effort.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/agents/models/test_command_line_responder_errors.py tests/agents/models/test_ollama_reasoning_effort.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/models/test_command_line_responder_errors.py tests/agents/models/test_ollama_reasoning_effort.py -q`

No `mypy` command: the files are under `tests/`.

## observation contract

- The pytest command passes as after cards 506 and 509.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Each file opens, after its licence header, with the one sentence above, and every command above returns 0.

## notes

- Inventory: `DECK-chunk-2-remaining.md`, group 4, rows G4-23 and G4-24 (no module docstring). Each sentence is under 100 columns (`W505`).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
