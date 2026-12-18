# Sprint 651 — `test_read_first_envelope.py` and `test_runs_on_a_record.py` open with one plain sentence

```yaml
---
id: 651
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `fbddbee4`. No written card before this one changes either file.

## scope

Give `tests/record/test_read_first_envelope.py` and `tests/record/test_runs_on_a_record.py`, which have no module docstring, a one-sentence docstring on line 3. The property to check: `ast.get_docstring` of each file returns the sentence below, and both pass.

## prerequisites

- none

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/record/test_read_first_envelope.py` (38 lines)
- `tests/record/test_runs_on_a_record.py` (173 lines)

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

- `tests/record/test_read_first_envelope.py`
- `tests/record/test_runs_on_a_record.py`

### Steps

1. In `tests/record/test_read_first_envelope.py`, line 3 is blank and line 4 is `from pathlib import Path`. After line 2 (`# Copyright (C) 2026 Peter Laffey`), insert this one line; the blank line 3 then follows it.

```python
"""Tests that `read_first_envelope` reads only a record's first frame."""
```

   The file is then 39 lines.

2. In `tests/record/test_runs_on_a_record.py`, line 3 is blank and line 4 is `from __future__ import annotations`. After line 2, insert this one line; the blank line 3 then follows it.

```python
"""Tests reading a record of several runs: its spans, graph, narration, topology and replay."""
```

   The file is then 174 lines.

### Content assertions

- `sed -n 3p tests/record/test_read_first_envelope.py` prints this line:

```text
"""Tests that `read_first_envelope` reads only a record's first frame."""
```

- `sed -n 3p tests/record/test_runs_on_a_record.py` prints `"""Tests reading a record of several runs: its spans, graph, narration, topology and replay."""`.
- `test -z "$(sed -n 4p tests/record/test_read_first_envelope.py)" && test -z "$(sed -n 4p tests/record/test_runs_on_a_record.py)"` returns 0.
- `test "$(wc -l < tests/record/test_read_first_envelope.py | tr -d ' ')" = 39 && test "$(wc -l < tests/record/test_runs_on_a_record.py | tr -d ' ')" = 174` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/record/test_read_first_envelope.py tests/record/test_runs_on_a_record.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/record/test_read_first_envelope.py tests/record/test_runs_on_a_record.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/record/test_read_first_envelope.py tests/record/test_runs_on_a_record.py -q`

No `mypy` command: the files are under `tests/`.

## observation contract

- The pytest command passes as at `fbddbee4` (one and nine tests).
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Each file opens, after its licence header, with the one sentence above, and every command above returns 0.

## notes

- Inventory: `DECK-chunk-2-remaining.md`, group 4, rows G4-45 and G4-46 (no module docstring). Each sentence is under 100 columns (`W505`).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
