# Sprint 636 — `test_command_line_prompt_on_standard_input.py` and `test_command_line_and_ollama_responders.py` open with one plain sentence

```yaml
---
id: 636
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `fbddbee4` as card 505 leaves both files: 505 changes import lines only (lines 17–19 of the first file, lines 8–9 and 24 of the second), keeps each file's length, and does not touch lines 1–8.

## scope

Replace the module docstring of `tests/agents/models/test_command_line_prompt_on_standard_input.py` (lines 3–8, which open with the card id "K348") with one plain sentence, and give `tests/agents/models/test_command_line_and_ollama_responders.py`, which has no module docstring, one. The property to check: each file's module docstring is the one line below, and both pass.

## prerequisites

- 505

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/agents/models/test_command_line_prompt_on_standard_input.py` (76 lines)
- `tests/agents/models/test_command_line_and_ollama_responders.py` (33 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the docstring lines change; no test is removed or skipped. The imports as card 505 leaves them stay.

## artifact contract

### Files created

- none

### Files modified

- `tests/agents/models/test_command_line_prompt_on_standard_input.py`
- `tests/agents/models/test_command_line_and_ollama_responders.py`

### Steps

1. In `tests/agents/models/test_command_line_prompt_on_standard_input.py`, replace lines 3–8.

   Old:

```python
"""K348: a CLI driver's prompt goes on standard input.

Before, the prompt was the command's last argument, and macOS refuses an argument list past
ARG_MAX (1,048,576 bytes, shared with the environment; a 1.1 MB argument fails with errno 7,
measured 2026-11-12). A stand-in CLI reports what reached it: its arguments and its stdin.
"""
```

   New:

```python
"""Tests that a command-line Responder sends its prompt on standard input, however long."""
```

   Line 4 stays blank and line 5 is then `from __future__ import annotations`. The file is then 71 lines.

2. In `tests/agents/models/test_command_line_and_ollama_responders.py`, line 3 is blank and line 4 is `import pytest`. After line 2 (`# Copyright (C) 2026 Peter Laffey`), insert this one line; the blank line 3 then follows it.

```python
"""Tests the command-line Responder's reply and failures, and the Ollama endpoint address."""
```

   The file is then 34 lines.

### Content assertions

- `sed -n 3p tests/agents/models/test_command_line_prompt_on_standard_input.py` prints `"""Tests that a command-line Responder sends its prompt on standard input, however long."""`.
- `sed -n 3p tests/agents/models/test_command_line_and_ollama_responders.py` prints `"""Tests the command-line Responder's reply and failures, and the Ollama endpoint address."""`.
- `test -z "$(sed -n 4p tests/agents/models/test_command_line_and_ollama_responders.py)"` returns 0.
- `test "$(wc -l < tests/agents/models/test_command_line_prompt_on_standard_input.py | tr -d ' ')" = 71 && test "$(wc -l < tests/agents/models/test_command_line_and_ollama_responders.py | tr -d ' ')" = 34` returns 0.
- `sh -c "! grep -q 'K348' tests/agents/models/test_command_line_prompt_on_standard_input.py"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/agents/models/test_command_line_prompt_on_standard_input.py tests/agents/models/test_command_line_and_ollama_responders.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/agents/models/test_command_line_prompt_on_standard_input.py tests/agents/models/test_command_line_and_ollama_responders.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/models/test_command_line_prompt_on_standard_input.py tests/agents/models/test_command_line_and_ollama_responders.py -q`

No `mypy` command: the files are under `tests/`.

## observation contract

- The pytest command passes as after card 505 (four and two tests).
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Each file's docstring is the one sentence above, and every command above returns 0.

## notes

- Inventory: `DECK-chunk-2-remaining.md`, group 4, rows G4-15 and G4-16. "K348" is a kernel sprint card's id; Settled G2 counts a card id as a sprint citation.
- Old paragraphs go (chunk 1 Settled 9). Each sentence is under 100 columns (`W505`).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
