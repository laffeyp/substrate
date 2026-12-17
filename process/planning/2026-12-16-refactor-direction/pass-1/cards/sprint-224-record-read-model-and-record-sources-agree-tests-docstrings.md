# Sprint 224 — the record read-model and sources-agree tests open with one plain sentence

```yaml
---
id: 224
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `76feb96b`. Card 102 changes import lines of `tests/record/test_record_read_model.py` and `tests/record/test_record_sources_agree.py` (181 and 76 lines kept); planned card 151 (not written) retargets the `ViewName` import of `test_record_read_model.py`. None touches the docstrings quoted below.

## scope

Replace the module docstrings of `tests/record/test_record_read_model.py` (which cites sprint 457 and stage 10) and `tests/record/test_record_sources_agree.py` (which cites sprint 459 and stage 10) with one plain sentence each, saying what the file tests. The property to check: each file's module docstring is one line, equal to the sentence below, and both files pass their fifteen tests.

## prerequisites

- 102 (lines 3–9 of both files are as quoted in steps 1 and 2)
- planned 151 (import lines of `test_record_read_model.py` only)
- Deck order: after 223.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/record/test_record_read_model.py` (181 lines at `76feb96b`)
- `tests/record/test_record_sources_agree.py` (76 lines)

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

- `tests/record/test_record_read_model.py`
- `tests/record/test_record_sources_agree.py`

### Steps

1. In `tests/record/test_record_read_model.py`, replace lines 3–9.

   Old:

```python
"""Sprint 457 (stage 10, A1): `Record`, the read model over the log.

Additive: nothing but this test reads `Record` yet. The checks run against the committed
fan-out-and-cancel record (typed events, the firing index, `explain` parity with
`explain_producer`), the committed record that holds all twelve lifecycle kinds, and a built
record that carries a blob Claim Check (resolved by default, raw through `events_raw`).
"""
```

   New:

```python
"""Tests `Record`, the read model that gives the events of a run record as typed Structs."""
```

   The file loses six lines; the blank line and `import msgspec` follow unchanged.

2. In `tests/record/test_record_sources_agree.py`, replace lines 3–9.

   Old:

```python
"""Sprint 459 (stage 10, A3): `run_graph`, `replay`, `assert_replayable`, `view_at` and
`decisions_between` read through `Record`.

Each gives one result for an opened `Record`, a record path and an envelope list, on every
record the record tests write themselves; and a held `Record` is
read once.
"""
```

   New:

```python
"""Tests that projections give one result for a `Record`, a record path and an envelope list."""
```

   The file is then 70 lines; the blank line and `from collections import Counter` follow unchanged.

### Content assertions

- `sed -n 3p tests/record/test_record_read_model.py` prints `"""Tests `Record`, the read model that gives the events of a run record as typed Structs."""`.
- `sed -n 3p tests/record/test_record_sources_agree.py` prints `"""Tests that projections give one result for a `Record`, a record path and an envelope list."""`.
- `sed -n 5p tests/record/test_record_read_model.py` prints `import msgspec`, and `test "$(wc -l < tests/record/test_record_sources_agree.py)" -eq 70` returns 0.
- `sh -c "! grep -qiE 'sprint|stage 10' tests/record/test_record_read_model.py tests/record/test_record_sources_agree.py"` returns 0.
- `head -1 tests/record/test_record_read_model.py tests/record/test_record_sources_agree.py | grep -c SPDX` prints `2`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/record/test_record_read_model.py tests/record/test_record_sources_agree.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/record/test_record_read_model.py tests/record/test_record_sources_agree.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/record/test_record_read_model.py tests/record/test_record_sources_agree.py -q`

No `mypy` command: both files are under `tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- The pytest command reports `15 passed` (6 and 9), as at `76feb96b`.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both files open, after the license header, with one plain sentence saying what they test, and every command above returns 0.

## notes

- Gap B of the review, entries 141 and 142 of the list in `DECK-chunk-1.md`. The sentence says what the file tests when pass 1 ends (deck Settled 9).
- No absolute line count is asserted for `test_record_read_model.py`: planned card 151 is not written, so the count it leaves is not known.
- `W505` holds docstrings to 100 columns; both new lines are within it.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
