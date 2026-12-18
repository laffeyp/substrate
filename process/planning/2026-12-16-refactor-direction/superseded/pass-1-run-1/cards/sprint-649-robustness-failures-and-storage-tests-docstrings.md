# Sprint 649 — `test_robustness_failures.py` and `test_robustness_storage_and_cooldown.py` open with one plain sentence

```yaml
---
id: 649
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `fbddbee4` as card 351 leaves `tests/kernel/test_robustness_storage_and_cooldown.py` (it changes line 7, an import, and keeps the file's length). No written card before this one changes `tests/kernel/test_robustness_failures.py`.

## scope

Give `tests/kernel/test_robustness_failures.py` and `tests/kernel/test_robustness_storage_and_cooldown.py`, which have no module docstring, a one-sentence docstring on line 3. The property to check: `ast.get_docstring` of each file returns the sentence below, and both pass.

## prerequisites

- 351

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/kernel/test_robustness_failures.py` (96 lines)
- `tests/kernel/test_robustness_storage_and_cooldown.py` (83 lines)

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

- `tests/kernel/test_robustness_failures.py`
- `tests/kernel/test_robustness_storage_and_cooldown.py`

### Steps

1. In `tests/kernel/test_robustness_failures.py`, line 3 is blank and line 4 is `import pytest`. After line 2 (`# Copyright (C) 2026 Peter Laffey`), insert this one line; the blank line 3 then follows it.

```python
"""Tests that a failing View, policy or finalisation payload ends the run with a record of it."""
```

   The file is then 97 lines.

2. In `tests/kernel/test_robustness_storage_and_cooldown.py`, line 3 is blank and line 4 is `import pytest`. After line 2, insert this one line; the blank line 3 then follows it.

```python
"""Tests the persistent record's lock, Trigger cooldowns and an oversized input's blob."""
```

   The file is then 84 lines.

### Content assertions

- `sed -n 3p tests/kernel/test_robustness_failures.py` prints `"""Tests that a failing View, policy or finalisation payload ends the run with a record of it."""`.
- `sed -n 3p tests/kernel/test_robustness_storage_and_cooldown.py` prints `"""Tests the persistent record's lock, Trigger cooldowns and an oversized input's blob."""`.
- `test -z "$(sed -n 4p tests/kernel/test_robustness_failures.py)" && test -z "$(sed -n 4p tests/kernel/test_robustness_storage_and_cooldown.py)"` returns 0.
- `test "$(wc -l < tests/kernel/test_robustness_failures.py | tr -d ' ')" = 97 && test "$(wc -l < tests/kernel/test_robustness_storage_and_cooldown.py | tr -d ' ')" = 84` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/kernel/test_robustness_failures.py tests/kernel/test_robustness_storage_and_cooldown.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/kernel/test_robustness_failures.py tests/kernel/test_robustness_storage_and_cooldown.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_robustness_failures.py tests/kernel/test_robustness_storage_and_cooldown.py -q`

No `mypy` command: the files are under `tests/`.

## observation contract

- The pytest command passes as after card 351 (seven and six tests).
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Each file opens, after its licence header, with the one sentence above, and every command above returns 0.

## notes

- Inventory: `DECK-chunk-2-remaining.md`, group 4, rows G4-41 and G4-42 (no module docstring). Each sentence is under 100 columns (`W505`).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
