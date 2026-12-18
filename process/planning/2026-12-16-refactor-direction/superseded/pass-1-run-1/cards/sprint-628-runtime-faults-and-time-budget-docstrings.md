# Sprint 628 — `runtime_faults.py` and `time_budget.py` open with one plain sentence

```yaml
---
id: 628
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `fbddbee4`. No card before this one changes either file (card 065, built at `fbddbee4`, retargeted `time_budget.py`'s imports).

## scope

Give `src/substrate/testing_support/runtime_faults.py` and `src/substrate/testing_support/time_budget.py`, which have no module docstring, a one-sentence docstring on line 3. The property to check: `ast.get_docstring` of each file returns the sentence below, and the tests that import them pass.

## prerequisites

- none

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/testing_support/runtime_faults.py` (35 lines)
- `src/substrate/testing_support/time_budget.py` (21 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the files above

### Invariants

- `process/signals/current.json` is not modified.
- No line other than the two inserted in each file changes; no code changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/testing_support/runtime_faults.py`
- `src/substrate/testing_support/time_budget.py`

### Steps

1. In `src/substrate/testing_support/runtime_faults.py`, after line 2 (`# Copyright (C) 2026 Peter Laffey`) and before line 3 (`from __future__ import annotations`), insert these two lines (the sentence, then a blank line):

```python
"""Patches the Runtime for tests: cancel a new Producer at once, or hold a resumed run's start."""

```

   The file is then 37 lines.

2. In `src/substrate/testing_support/time_budget.py`, after line 2 (`# Copyright (C) 2026 Peter Laffey`) and before line 3 (`from __future__ import annotations`), insert these two lines:

```python
"""Runs a topology with no time budget and reads its record back with the default budget."""

```

   The file is then 23 lines.

### Content assertions

- `sed -n 3p src/substrate/testing_support/runtime_faults.py` prints `"""Patches the Runtime for tests: cancel a new Producer at once, or hold a resumed run's start."""`.
- `sed -n 3p src/substrate/testing_support/time_budget.py` prints `"""Runs a topology with no time budget and reads its record back with the default budget."""`.
- `test "$(wc -l < src/substrate/testing_support/runtime_faults.py | tr -d ' ')" = 37 && test "$(wc -l < src/substrate/testing_support/time_budget.py | tr -d ' ')" = 23` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import ast; assert all(ast.get_docstring(ast.parse(open('src/substrate/testing_support/' + n).read())) for n in ('runtime_faults.py', 'time_budget.py'))"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/testing_support/runtime_faults.py src/substrate/testing_support/time_budget.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/testing_support/runtime_faults.py src/substrate/testing_support/time_budget.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/testing_support/runtime_faults.py src/substrate/testing_support/time_budget.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_cancel_before_start.py tests/kernel/test_hold_resumed_run_start.py tests/examples/test_golden_master.py tests/examples/test_game_of_life.py tests/agents/patterns/test_code_review_golden_master.py -q -m "not realmodel"`

## observation contract

- The pytest command passes as at `fbddbee4`. The three golden-master files compare a fresh run read through `run_as_recorded` with a committed record; a docstring changes neither.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Each file opens, after its licence header, with the one sentence above, and every command above returns 0.

## notes

- Inventory: `DECK-chunk-2-remaining.md`, rows G3-6 and G3-7. Left without a card by Settled T3 of `DECK-chunk-2-testing-support.md`; this card meets its revisit condition. Chunk 1 Settled 5 and 9.
- Each sentence is under 100 columns (`W505`).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
