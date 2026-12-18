# Sprint 643 — `test_best_of_n_fragment.py` and `test_best_of_n_join.py` open with one plain sentence

```yaml
---
id: 643
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `fbddbee4`. No card written by 2026-12-17 that is numbered below 643 lists either file under "Files modified" (`DECK-chunk-2-remaining.md`, search S4).

## scope

Give `tests/agents/patterns/test_best_of_n_fragment.py` and `tests/agents/patterns/test_best_of_n_join.py`, which have no module docstring, a one-sentence docstring on line 3. The property to check: `ast.get_docstring` of each file returns the sentence below, and both pass.

## prerequisites

- none

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/agents/patterns/test_best_of_n_fragment.py` (28 lines)
- `tests/agents/patterns/test_best_of_n_join.py` (36 lines)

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

- `tests/agents/patterns/test_best_of_n_fragment.py`
- `tests/agents/patterns/test_best_of_n_join.py`

### Steps

1. In `tests/agents/patterns/test_best_of_n_fragment.py`, line 3 is blank and line 4 is `from __future__ import annotations`. After line 2 (`# Copyright (C) 2026 Peter Laffey`), insert this one line; the blank line 3 then follows it.

```python
"""Tests that `best_of_n_fragment` returns a Fragment of the four best-of-N parts."""
```

   The file is then 29 lines.

2. In `tests/agents/patterns/test_best_of_n_join.py`, after line 2 and before line 3 (`from substrate.record.record_reader import read_record`), insert these two lines (the sentence, then a blank line):

```python
"""Tests that the best-of-N judge fires once a round, after that round's Nth verdict."""

```

   The file is then 38 lines.

### Content assertions

- `sed -n 3p tests/agents/patterns/test_best_of_n_fragment.py` prints `"""Tests that `best_of_n_fragment` returns a Fragment of the four best-of-N parts."""`.
- `sed -n 3p tests/agents/patterns/test_best_of_n_join.py` prints `"""Tests that the best-of-N judge fires once a round, after that round's Nth verdict."""`.
- `test -z "$(sed -n 4p tests/agents/patterns/test_best_of_n_fragment.py)" && test -z "$(sed -n 4p tests/agents/patterns/test_best_of_n_join.py)"` returns 0.
- `test "$(wc -l < tests/agents/patterns/test_best_of_n_fragment.py | tr -d ' ')" = 29 && test "$(wc -l < tests/agents/patterns/test_best_of_n_join.py | tr -d ' ')" = 38` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/agents/patterns/test_best_of_n_fragment.py tests/agents/patterns/test_best_of_n_join.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/agents/patterns/test_best_of_n_fragment.py tests/agents/patterns/test_best_of_n_join.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/patterns/test_best_of_n_fragment.py tests/agents/patterns/test_best_of_n_join.py -q`

No `mypy` command: the files are under `tests/`.

## observation contract

- The pytest command passes as at `fbddbee4` (one test in each file).
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Each file opens, after its licence header, with the one sentence above, and every command above returns 0.

## notes

- Inventory: `DECK-chunk-2-remaining.md`, group 4, rows G4-29 and G4-30 (no module docstring). If a card of another chunk, written later, changes an import line of either file before this one runs, the steps still hold: they quote only lines 1–4. Each sentence is under 100 columns (`W505`).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
