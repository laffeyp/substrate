# Sprint 482 — the two check modules say which checks they hold

```yaml
---
id: 482
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `fbddbee4` as card 349 leaves it. Card 349 changes line 15 of `src/substrate/conformance/record_checks.py` (the exceptions import, to `..record.exceptions`) and no other line; lines 1–5 and the line count are the same before and after 349.

## scope

Give `src/substrate/conformance/run_checks.py` and `src/substrate/conformance/record_checks.py`, which have no module docstring, one plain sentence each saying which conformance checks the file holds. The property to check: each file's line 3 is the sentence below and the conformance tests pass.

## prerequisites

- 349 (changes line 15 of `src/substrate/conformance/record_checks.py`)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/conformance/run_checks.py` (306 lines)
- `src/substrate/conformance/record_checks.py` (234 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the files above

### Invariants

- `process/signals/current.json` is not modified.
- Lines 1–2 of each file, the license header, are not changed; every line from line 3 on keeps its text and order. Neither file has a NOTE comment.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/conformance/run_checks.py`
- `src/substrate/conformance/record_checks.py`

### Steps

1. In `src/substrate/conformance/run_checks.py`, insert this line after line 2 (`# Copyright (C) 2026 Peter Laffey`):

```python
"""Conformance checks 1 to 9, on how a run behaves, and the counter topology they share."""
```

   The file is then 307 lines; line 4 is blank and line 5 `from __future__ import annotations`.

2. In `src/substrate/conformance/record_checks.py`, insert this line after line 2:

```python
"""Conformance checks 10 to 17, which check the record a run leaves and how fast it is written."""
```

   The file is then 235 lines; line 4 is blank and line 5 `from __future__ import annotations`.

### Content assertions

- `sed -n 3p src/substrate/conformance/run_checks.py` prints `"""Conformance checks 1 to 9, on how a run behaves, and the counter topology they share."""`.
- `test "$(wc -l < src/substrate/conformance/run_checks.py | tr -d ' ')" = 307` returns 0.
- `sed -n 3p src/substrate/conformance/record_checks.py` prints `"""Conformance checks 10 to 17, which check the record a run leaves and how fast it is written."""`.
- `test "$(wc -l < src/substrate/conformance/record_checks.py | tr -d ' ')" = 235` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/conformance/run_checks.py src/substrate/conformance/record_checks.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/conformance/run_checks.py src/substrate/conformance/record_checks.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/conformance/run_checks.py src/substrate/conformance/record_checks.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/conformance/test_conformance.py tests/library/test_composition.py -q`

## observation contract

- The pytest command passes as at `fbddbee4`.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both files open with one plain sentence naming their checks, and every command above returns 0.

## notes

- Inventory instances D5 (`run_checks.py`) and D6 (`record_checks.py`), modules with no docstring. The plan: "Each file says in one line which check it is."
- `run_checks.py:45` defines `FailReason`, which nothing in either repository uses (`git grep -n FailReason` prints that line only). Dead code is not a pass-1 concern; this card leaves it.
- The sentences are 91 and 98 columns; `W505` allows 100.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept (the module description).
