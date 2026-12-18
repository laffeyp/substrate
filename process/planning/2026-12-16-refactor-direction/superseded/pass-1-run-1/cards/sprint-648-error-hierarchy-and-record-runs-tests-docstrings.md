# Sprint 648 — `test_error_hierarchy.py` and `test_record_runs.py` open with one plain sentence

```yaml
---
id: 648
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `fbddbee4` as card 350 leaves `tests/kernel/test_error_hierarchy.py`: 350 replaces lines 6–17 with eleven lines, so the file is then 29 lines, and lines 1–5 are unchanged. No written card before this one changes `tests/kernel/test_record_runs.py`.

## scope

Give `tests/kernel/test_error_hierarchy.py` and `tests/kernel/test_record_runs.py`, which have no module docstring, a one-sentence docstring on line 3. The property to check: `ast.get_docstring` of each file returns the sentence below, and both pass.

## prerequisites

- 350

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/kernel/test_error_hierarchy.py` (30 lines at `fbddbee4`, 29 after card 350)
- `tests/kernel/test_record_runs.py` (48 lines)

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

- `tests/kernel/test_error_hierarchy.py`
- `tests/kernel/test_record_runs.py`

### Steps

1. In `tests/kernel/test_error_hierarchy.py`, lines 3 and 4 are blank and line 5 is `def test_public_exception_hierarchy_is_rooted_at_substrate_error():`. After line 2 (`# Copyright (C) 2026 Peter Laffey`), insert this one line; the blank lines 3 and 4 then follow it as lines 4 and 5, and the `def` is line 6. `ruff format` keeps two blank lines between a module docstring and a top-level `def`, so both blank lines stay.

```python
"""Tests that each public substrate exception is a subclass of `SubstrateError`."""
```

   The file is then 30 lines.

2. In `tests/kernel/test_record_runs.py`, line 3 is blank and line 4 is `from __future__ import annotations`. After line 2 (`# Copyright (C) 2026 Peter Laffey`), insert this one line; the blank line 3 then follows it.

```python
"""Tests that a follower attached before a record's first run gets every frame of every run."""
```

   The file is then 49 lines.

### Content assertions

- `sed -n 3p tests/kernel/test_error_hierarchy.py` prints this line:

```text
"""Tests that each public substrate exception is a subclass of `SubstrateError`."""
```

- `test -z "$(sed -n 4,5p tests/kernel/test_error_hierarchy.py)"` returns 0.
- `sed -n 6p tests/kernel/test_error_hierarchy.py` prints `def test_public_exception_hierarchy_is_rooted_at_substrate_error():`.
- `sed -n 3p tests/kernel/test_record_runs.py` prints `"""Tests that a follower attached before a record's first run gets every frame of every run."""`.
- `test "$(wc -l < tests/kernel/test_error_hierarchy.py | tr -d ' ')" = 30 && test "$(wc -l < tests/kernel/test_record_runs.py | tr -d ' ')" = 49` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/kernel/test_error_hierarchy.py tests/kernel/test_record_runs.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/kernel/test_error_hierarchy.py tests/kernel/test_record_runs.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_error_hierarchy.py tests/kernel/test_record_runs.py -q`

No `mypy` command: the files are under `tests/`.

## observation contract

- The pytest command passes as after card 350 (one test in each file).
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Each file opens, after its licence header, with the one sentence above, and every command above returns 0.

## notes

- Inventory: `DECK-chunk-2-remaining.md`, group 4, rows G4-39 and G4-40 (no module docstring). Step 1 inserts the docstring and keeps both blank lines, because the next line is a `def` (deck Settled G5). Each sentence is under 100 columns (`W505`).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
