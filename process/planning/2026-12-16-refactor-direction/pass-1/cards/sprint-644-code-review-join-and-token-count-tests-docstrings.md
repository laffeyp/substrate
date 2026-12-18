# Sprint 644 — `test_code_review_join.py` and `test_token_count.py` open with one plain sentence

```yaml
---
id: 644
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `fbddbee4` as card 514 leaves `tests/agents/test_token_count.py` (it changes line 5, an import, and keeps the file's length). No written card before this one changes `tests/agents/patterns/test_code_review_join.py`.

## scope

Give `tests/agents/patterns/test_code_review_join.py` and `tests/agents/test_token_count.py`, which have no module docstring, a one-sentence docstring on line 3. The property to check: `ast.get_docstring` of each file returns the sentence below, and both pass.

## prerequisites

- 514

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/agents/patterns/test_code_review_join.py` (21 lines)
- `tests/agents/test_token_count.py` (13 lines)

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

- `tests/agents/patterns/test_code_review_join.py`
- `tests/agents/test_token_count.py`

### Steps

1. In `tests/agents/patterns/test_code_review_join.py`, after line 2 (`# Copyright (C) 2026 Peter Laffey`) and before line 3 (`from __future__ import annotations`), insert these two lines (the sentence, then a blank line):

```python
"""Tests that the code-review judge fires once, at the quorum critique."""

```

   The file is then 23 lines.

2. In `tests/agents/test_token_count.py`, after line 2 and before line 3 (`from __future__ import annotations`), insert these two lines:

```python
"""Tests the Claude tokenizer's counts on fixed texts, and the Claude factor."""

```

   The file is then 15 lines.

### Content assertions

- `sed -n 3p tests/agents/patterns/test_code_review_join.py` prints `"""Tests that the code-review judge fires once, at the quorum critique."""`.
- `sed -n 3p tests/agents/test_token_count.py` prints `"""Tests the Claude tokenizer's counts on fixed texts, and the Claude factor."""`.
- `test "$(wc -l < tests/agents/patterns/test_code_review_join.py | tr -d ' ')" = 23 && test "$(wc -l < tests/agents/test_token_count.py | tr -d ' ')" = 15` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/agents/patterns/test_code_review_join.py tests/agents/test_token_count.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/agents/patterns/test_code_review_join.py tests/agents/test_token_count.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/patterns/test_code_review_join.py tests/agents/test_token_count.py -q`

No `mypy` command: the files are under `tests/`.

## observation contract

- The pytest command passes as at `fbddbee4` (one test in each file).
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Each file opens, after its licence header, with the one sentence above, and every command above returns 0.

## notes

- Inventory: `DECK-chunk-2-remaining.md`, group 4, rows G4-31 and G4-32 (no module docstring). Each sentence is under 100 columns (`W505`).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
