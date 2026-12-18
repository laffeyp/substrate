# Sprint 215 — the routes and runtime tests open with one plain sentence

```yaml
---
id: 215
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `76feb96b`. Card 089 changes import lines of `tests/kernel/test_routes.py` and card 090 changes line 17 of `tests/kernel/test_runtime.py`; each keeps its file's line count and leaves the docstring as quoted below.

## scope

Replace the module docstrings of `tests/kernel/test_routes.py` (which cites kernel Decision #8) and `tests/kernel/test_runtime.py` (which cites §3.2 and §3.3) with one plain sentence each, saying what the file tests. The property to check: each file's module docstring is one line, equal to the sentence below, and both files pass their six tests.

## prerequisites

- 089 (changes import lines of `test_routes.py`; the file stays 105 lines and line 3 is as quoted in step 1)
- 090 (changes line 17 of `test_runtime.py`; the file stays 130 lines and lines 3–6 are as quoted in step 2)
- Deck order: after 214.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/kernel/test_routes.py` (105 lines)
- `tests/kernel/test_runtime.py` (130 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Lines 1–2, the license header, are not changed in either file. Neither file has a NOTE comment.
- Only the docstring lines below change; no import, test or helper changes. No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/kernel/test_routes.py`
- `tests/kernel/test_runtime.py`

### Steps

1. In `tests/kernel/test_routes.py`, replace line 3.

   Old:

```python
"""Routes + same-cycle staging (kernel Decision #8) and the unsealable-input path."""
```

   New:

```python
"""Tests Route staging within one cycle, and InputBuildFailed for an input that cannot be sealed."""
```

   The file stays 105 lines; the blank line and `from enum import StrEnum` follow unchanged.

2. In `tests/kernel/test_runtime.py`, replace lines 3–6.

   Old:

```python
"""End-to-end runtime tests against the design-spec event-sequence oracle (§3.2, §3.3).

These are the anti-drift proof: a topology runs, and the persisted record's event
sequence is asserted exactly (single-producer) or by event/count (concurrent)."""
```

   New:

```python
"""Tests the events a run records for one Producer, a Trigger and an invalid emission."""
```

   The file is then 127 lines; the blank line and `from msgspec import Struct` follow unchanged.

### Content assertions

- `sed -n 3p tests/kernel/test_routes.py` prints `"""Tests Route staging within one cycle, and InputBuildFailed for an input that cannot be sealed."""`.
- `sed -n 3p tests/kernel/test_runtime.py` prints `"""Tests the events a run records for one Producer, a Trigger and an invalid emission."""`.
- `test "$(wc -l < tests/kernel/test_routes.py)" -eq 105 && test "$(wc -l < tests/kernel/test_runtime.py)" -eq 127` returns 0.
- `sh -c "! grep -qE 'Decision #|§|anti-drift' tests/kernel/test_routes.py tests/kernel/test_runtime.py"` returns 0.
- `head -1 tests/kernel/test_routes.py tests/kernel/test_runtime.py | grep -c SPDX` prints `2`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/kernel/test_routes.py tests/kernel/test_runtime.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/kernel/test_routes.py tests/kernel/test_runtime.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_routes.py tests/kernel/test_runtime.py -q`

No `mypy` command: both files are under `tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- The pytest command reports `6 passed` (2 and 4), as at `76feb96b`.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both files open, after the license header, with one plain sentence saying what they test, and every command above returns 0.

## notes

- Gap B of the review, entries 123 and 124 of the list in `DECK-chunk-1.md`. The sentence says what the file tests when pass 1 ends (deck Settled 9); the decision and section citations go.
- `W505` holds docstrings to 100 columns; the new lines are 100 and 89 columns.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
