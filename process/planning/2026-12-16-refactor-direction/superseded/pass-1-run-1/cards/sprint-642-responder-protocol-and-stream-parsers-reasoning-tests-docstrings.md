# Sprint 642 — `test_responder_protocol.py` and `test_stream_parsers_reasoning.py` open with one plain sentence

```yaml
---
id: 642
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `fbddbee4` as cards 511 (four import lines of the first file, line 3 among them) and 512 (line 8 of the second) leave them; each changes import lines in place and keeps the file's length. This card inserts above line 3 and quotes no line they change.

## scope

Give `tests/agents/models/test_responder_protocol.py` and `tests/agents/models/test_stream_parsers_reasoning.py`, which have no module docstring, a one-sentence docstring on line 3. The property to check: `ast.get_docstring` of each file returns the sentence below, and both pass.

## prerequisites

- 511, 512

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/agents/models/test_responder_protocol.py` (24 lines)
- `tests/agents/models/test_stream_parsers_reasoning.py` (70 lines)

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

- `tests/agents/models/test_responder_protocol.py`
- `tests/agents/models/test_stream_parsers_reasoning.py`

### Steps

1. In `tests/agents/models/test_responder_protocol.py`, after line 2 (`# Copyright (C) 2026 Peter Laffey`) and before line 3 (the import of `Responder`, from whichever module card 511 leaves it), insert these two lines (the sentence, then a blank line):

```python
"""Tests that `Responder` is a structural Protocol any class with `respond` satisfies."""

```

   The file is then 26 lines.

2. In `tests/agents/models/test_stream_parsers_reasoning.py`, after line 2 and before line 3 (`from __future__ import annotations`), insert these two lines:

```python
"""Tests that the harness stream parsers read thinking, interim text, tool calls and usage."""

```

   The file is then 72 lines.

### Content assertions

- `sed -n 3p tests/agents/models/test_responder_protocol.py` prints `"""Tests that `Responder` is a structural Protocol any class with `respond` satisfies."""`.
- `sed -n 3p tests/agents/models/test_stream_parsers_reasoning.py` prints `"""Tests that the harness stream parsers read thinking, interim text, tool calls and usage."""`.
- `test -z "$(sed -n 4p tests/agents/models/test_responder_protocol.py)" && test -z "$(sed -n 4p tests/agents/models/test_stream_parsers_reasoning.py)"` returns 0.
- `test "$(wc -l < tests/agents/models/test_responder_protocol.py | tr -d ' ')" = 26 && test "$(wc -l < tests/agents/models/test_stream_parsers_reasoning.py | tr -d ' ')" = 72` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/agents/models/test_responder_protocol.py tests/agents/models/test_stream_parsers_reasoning.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/agents/models/test_responder_protocol.py tests/agents/models/test_stream_parsers_reasoning.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/models/test_responder_protocol.py tests/agents/models/test_stream_parsers_reasoning.py -q`

No `mypy` command: the files are under `tests/`.

## observation contract

- The pytest command passes as after cards 511 and 512 (one and four tests).
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Each file opens, after its licence header, with the one sentence above, and every command above returns 0.

## notes

- Inventory: `DECK-chunk-2-remaining.md`, group 4, rows G4-27 and G4-28 (no module docstring). Each sentence is under 100 columns (`W505`).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
