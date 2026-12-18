# Sprint 223 — the record-comparator and record-integrity tests open with one plain sentence

```yaml
---
id: 223
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `76feb96b`. No card before this one changes `tests/record/test_record_comparator.py`; card 101 changes import lines of `tests/record/test_record_integrity.py` (197 lines kept) and leaves its docstring as quoted below.

## scope

Replace the module docstrings of `tests/record/test_record_comparator.py` (which cites sprint 359) and `tests/record/test_record_integrity.py` (which cites sprint 250 and audit findings F009–F040) with one plain sentence each, saying what the file tests. The property to check: each file's module docstring is one line, equal to the sentence below, and both files pass their eleven tests.

## prerequisites

- 101 (`test_record_integrity.py` stays 197 lines; lines 3–14 are as quoted in step 2)
- Deck order: after 222.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/record/test_record_comparator.py` (125 lines)
- `tests/record/test_record_integrity.py` (197 lines)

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

- `tests/record/test_record_comparator.py`
- `tests/record/test_record_integrity.py`

### Steps

1. In `tests/record/test_record_comparator.py`, replace lines 3–19.

   Old:

```python
"""Sprint 359 — the all-frames, name-map record comparator.

`all_divergences(rec_a, rec_b, name_map)` is the sibling of `first_divergence`: it applies a
committed old->new name map to record A's names and returns EVERY post-mapping frame difference,
each naming the frame seq and the field, excluding exactly what `first_divergence` excludes
(run_id, instance ULIDs, `t`). This file is the card's observation contract, run for real:

  1. Two equivalent records -> empty list (a fresh round-robin run vs its committed record).
  2. One flipped payload field in a copy of the committed record -> the comparator names that
     frame seq and the field.
  3. A renamed producer in a copy + the matching map -> no difference; remove the map entry and
     the rename is reported, naming the field.

Plus the card invariant: an empty map's verdict equals `first_divergence is None`, in both
directions. The committed record is read-only; every mutation is on an in-memory deep copy
(`load_envelopes` accepts an iterable of envelopes), so no committed record is ever altered.
"""
```

   New:

```python
"""Tests `all_divergences`, every frame difference between two records after a name map."""
```

   The file is then 109 lines; the blank line and `from __future__ import annotations` follow unchanged.

2. In `tests/record/test_record_integrity.py`, replace lines 3–14.

   Old:

```python
"""Sprint 250: record integrity and the Claim Check (lens audit F009–F040, K250).

Each test is one audit finding, shown red against the old code before the fix:
- F019/F040: an injected event over the blob threshold is offloaded, and one over the frame
  limit no longer makes the record unreadable;
- F020: an append that raises consumes no seq;
- F009/F015: a closed run's manifest keeps its run_id and replay ceiling;
- F029: a pause that a resume followed is not the run's state;
- F012: a frame holding NaN is cut by recovery, not a crash;
- F013: a torn last sidecar line is skipped;
- F038: narration reads an offloaded payload's fields, not its stub.
"""
```

   New:

```python
"""Tests record integrity: offloaded injected events, seq gaps, manifests, NaN frames, sidecars."""
```

   The file is then 186 lines; the blank line and `from __future__ import annotations` follow unchanged.

### Content assertions

- `sed -n 3p tests/record/test_record_comparator.py` prints `"""Tests `all_divergences`, every frame difference between two records after a name map."""`.
- `sed -n 3p tests/record/test_record_integrity.py` prints `"""Tests record integrity: offloaded injected events, seq gaps, manifests, NaN frames, sidecars."""`.
- `test "$(wc -l < tests/record/test_record_comparator.py)" -eq 109 && test "$(wc -l < tests/record/test_record_integrity.py)" -eq 186` returns 0.
- `sh -c "! grep -qiE 'sprint|F0[0-9][0-9]|K250|lens audit' tests/record/test_record_comparator.py tests/record/test_record_integrity.py"` returns 0.
- `head -1 tests/record/test_record_comparator.py tests/record/test_record_integrity.py | grep -c SPDX` prints `2`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/record/test_record_comparator.py tests/record/test_record_integrity.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/record/test_record_comparator.py tests/record/test_record_integrity.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/record/test_record_comparator.py tests/record/test_record_integrity.py -q`

No `mypy` command: both files are under `tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- The pytest command reports `11 passed` (4 and 7), as at `76feb96b`.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both files open, after the license header, with one plain sentence saying what they test, and every command above returns 0.

## notes

- Gap B of the review, entries 139 and 140 of the list in `DECK-chunk-1.md`. The sentence says what the file tests when pass 1 ends (deck Settled 9).
- `test_record_integrity.py` line 169 (158 after this card) is over 100 columns; it is a bytes literal in code, which `ruff format` leaves and `E501` is not selected for, so `ruff check` exits 0 at `76feb96b` and after this card.
- `W505` holds docstrings to 100 columns; the new lines are 91 and 99 columns.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
