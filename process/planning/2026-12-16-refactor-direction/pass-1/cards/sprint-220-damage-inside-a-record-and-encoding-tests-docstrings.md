# Sprint 220 — the damage-inside-a-record and encoding tests open with one plain sentence

```yaml
---
id: 220
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `76feb96b`. Card 097 changes import lines of `tests/record/test_damage_inside_a_record.py` (275 lines kept) and card 098 import lines of `tests/record/test_encoding.py` (74 lines kept); neither touches the docstrings quoted below.

## scope

Replace the module docstrings of `tests/record/test_damage_inside_a_record.py` (which cites technical §3.3) and `tests/record/test_encoding.py` (which cites technical spec §4) with one plain sentence each, saying what the file tests. The property to check: each file's module docstring is one line, equal to the sentence below, and both files pass their 34 tests.

## prerequisites

- 097 (`test_damage_inside_a_record.py` stays 275 lines; lines 3–5 are as quoted in step 1)
- 098 (`test_encoding.py` stays 74 lines; line 3 is as quoted in step 2)
- Deck order: after 219.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/record/test_damage_inside_a_record.py` (275 lines)
- `tests/record/test_encoding.py` (74 lines)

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

- `tests/record/test_damage_inside_a_record.py`
- `tests/record/test_encoding.py`

### Steps

1. In `tests/record/test_damage_inside_a_record.py`, replace lines 3–5.

   Old:

```python
"""A bad line with a good line after it is damage, not a torn tail (technical §3.3): every reader of
the open segment raises and no byte of the file changes. A torn tail, and a bad last line with
nothing after it, are cut as before."""
```

   New:

```python
"""Tests that a bad line before a good one is damage that readers report, not a torn tail to cut."""
```

   The file is then 273 lines; the blank line and `from __future__ import annotations` follow unchanged.

2. In `tests/record/test_encoding.py`, replace line 3.

   Old:

```python
"""Tests for canonical encoding (src/substrate/encoding.py) — technical spec §4."""
```

   New:

```python
"""Tests canonical encoding: key order, content hashes and the values it refuses."""
```

   The file stays 74 lines; the blank line and `import math` follow unchanged.

### Content assertions

- `sed -n 3p tests/record/test_damage_inside_a_record.py` prints `"""Tests that a bad line before a good one is damage that readers report, not a torn tail to cut."""`.
- `sed -n 3p tests/record/test_encoding.py` prints `"""Tests canonical encoding: key order, content hashes and the values it refuses."""`.
- `test "$(wc -l < tests/record/test_damage_inside_a_record.py)" -eq 273 && test "$(wc -l < tests/record/test_encoding.py)" -eq 74` returns 0.
- `sh -c "! grep -qE '§|technical' tests/record/test_damage_inside_a_record.py tests/record/test_encoding.py"` returns 0.
- `head -1 tests/record/test_damage_inside_a_record.py tests/record/test_encoding.py | grep -c SPDX` prints `2`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/record/test_damage_inside_a_record.py tests/record/test_encoding.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/record/test_damage_inside_a_record.py tests/record/test_encoding.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/record/test_damage_inside_a_record.py tests/record/test_encoding.py -q`

No `mypy` command: both files are under `tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- The pytest command reports `34 passed` (25 and 9), as at `76feb96b`.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both files open, after the license header, with one plain sentence saying what they test, and every command above returns 0.

## notes

- Gap B of the review, entries 133 and 134 of the list in `DECK-chunk-1.md`. The sentence says what the file tests when pass 1 ends (deck Settled 9). Card 098's note left the `test_encoding.py` docstring for this card; the path it named goes with the section mark.
- `W505` holds docstrings to 100 columns; the new lines are 100 and 84 columns.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
