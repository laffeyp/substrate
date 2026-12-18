# Sprint 641 — `test_ollama_request.py` and `test_ollama_stream_tools.py` open with one plain sentence

```yaml
---
id: 641
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `fbddbee4` as cards 509 (line 7 of the first file) and 510 (lines 12–13 of the second) leave them; each changes import lines only and keeps the file's length.

## scope

Give `tests/agents/models/test_ollama_request.py` and `tests/agents/models/test_ollama_stream_tools.py`, which have no module docstring, a one-sentence docstring on line 3. The property to check: `ast.get_docstring` of each file returns the sentence below, and both pass.

## prerequisites

- 509, 510

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/agents/models/test_ollama_request.py` (27 lines)
- `tests/agents/models/test_ollama_stream_tools.py` (150 lines)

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

- `tests/agents/models/test_ollama_request.py`
- `tests/agents/models/test_ollama_stream_tools.py`

### Steps

1. In `tests/agents/models/test_ollama_request.py`, after line 2 (`# Copyright (C) 2026 Peter Laffey`) and before line 3 (`import pytest`), insert these two lines (the sentence, then a blank line):

```python
"""Tests that Ollama requests carry a token cap and a truncated reply fails loud."""

```

   The file is then 29 lines.

2. In `tests/agents/models/test_ollama_stream_tools.py`, line 3 is blank and line 4 is `from __future__ import annotations`. After line 2, insert this one line; the blank line 3 then follows it.

```python
"""Tests the Ollama Responder's streamed tool turn: deltas, tool calls, usage and truncation."""
```

   The file is then 151 lines.

### Content assertions

- `sed -n 3p tests/agents/models/test_ollama_request.py` prints `"""Tests that Ollama requests carry a token cap and a truncated reply fails loud."""`.
- `sed -n 3p tests/agents/models/test_ollama_stream_tools.py` prints `"""Tests the Ollama Responder's streamed tool turn: deltas, tool calls, usage and truncation."""`.
- `test -z "$(sed -n 4p tests/agents/models/test_ollama_request.py)" && test -z "$(sed -n 4p tests/agents/models/test_ollama_stream_tools.py)"` returns 0.
- `test "$(wc -l < tests/agents/models/test_ollama_request.py | tr -d ' ')" = 29 && test "$(wc -l < tests/agents/models/test_ollama_stream_tools.py | tr -d ' ')" = 151` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/agents/models/test_ollama_request.py tests/agents/models/test_ollama_stream_tools.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/agents/models/test_ollama_request.py tests/agents/models/test_ollama_stream_tools.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/models/test_ollama_request.py tests/agents/models/test_ollama_stream_tools.py -q`

No `mypy` command: the files are under `tests/`.

## observation contract

- The pytest command passes as after cards 509 and 510 (one and four tests).
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Each file opens, after its licence header, with the one sentence above, and every command above returns 0.

## notes

- Inventory: `DECK-chunk-2-remaining.md`, group 4, rows G4-25 and G4-26 (no module docstring). Each sentence is under 100 columns (`W505`).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
