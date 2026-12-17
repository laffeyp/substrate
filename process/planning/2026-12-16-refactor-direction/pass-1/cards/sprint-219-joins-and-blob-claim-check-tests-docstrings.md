# Sprint 219 — the joins and blob claim-check tests open with one plain sentence

```yaml
---
id: 219
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `76feb96b`. Card 093 changes import lines of `tests/library/test_joins.py` (103 lines kept) and card 097 import lines of `tests/record/test_blob_claim_check.py` (141 lines kept); planned cards 150 and 151 (not written) retarget the `ViewName` import of each. None touches the docstrings quoted below.

## scope

Replace the module docstrings of `tests/library/test_joins.py` (which cites sprint 449 and stage 9) and `tests/record/test_blob_claim_check.py` (which cites sprint 095 and technical §3.7) with one plain sentence each, saying what the file tests. The property to check: each file's module docstring is one line, equal to the sentence below, and both files pass their eight tests.

## prerequisites

- 093 and planned 150 (import lines of `test_joins.py` only; lines 3–7 are as quoted in step 1)
- 097 and planned 151 (import lines of `test_blob_claim_check.py` only; lines 3–10 are as quoted in step 2)
- Deck order: after 218.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/library/test_joins.py` (103 lines at `76feb96b`)
- `tests/record/test_blob_claim_check.py` (141 lines at `76feb96b`)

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

- `tests/library/test_joins.py`
- `tests/record/test_blob_claim_check.py`

### Steps

1. In `tests/library/test_joins.py`, replace lines 3–7.

   Old:

```python
"""Sprint 449 — `Join`, the named fan-in (stage 9, card 1).

Unit: `Join.ready` is false at count-1 and true at count, grouped by `key`, on both trigger APIs
(the raw `TriggerContext` and the typed `Ctx`); with no `key` the whole View is one group.
"""
```

   New:

```python
"""Tests that `Join` groups the events of a View by key and is ready at its count."""
```

   The file loses four lines; the blank line and `from types import SimpleNamespace` follow unchanged.

2. In `tests/record/test_blob_claim_check.py`, replace lines 3–10.

   Old:

```python
"""Sprint 095: an oversized payload is a Claim Check on the record (technical §3.7), and every
reader that consumes payload contents redeems it the same way.

The record keeps the `{"$blob", "bytes"}` stub (byte-identical replay depends on it). A View sees
the full payload live AND after resume, when the View is rebuilt from the record (Fowler, Event
Sourcing: state rebuilt from the log must equal the live state). Before this sprint the resume fold
handed the View the stub, so a Trigger reading a field of it raised and was quarantined.
"""
```

   New:

```python
"""Tests that an oversized payload is stored as a blob stub that every payload reader resolves."""
```

   The file loses seven lines; the blank line and `from msgspec import Struct` follow unchanged.

### Content assertions

- `sed -n 3p tests/library/test_joins.py` prints `"""Tests that `Join` groups the events of a View by key and is ready at its count."""`.
- `sed -n 3p tests/record/test_blob_claim_check.py` prints `"""Tests that an oversized payload is stored as a blob stub that every payload reader resolves."""`.
- `sed -n 5p tests/library/test_joins.py` prints `from types import SimpleNamespace`, and `sed -n 5p tests/record/test_blob_claim_check.py` prints `from msgspec import Struct`.
- `sh -c "! grep -qiE 'sprint|stage 9|§' tests/library/test_joins.py tests/record/test_blob_claim_check.py"` returns 0.
- `head -1 tests/library/test_joins.py tests/record/test_blob_claim_check.py | grep -c SPDX` prints `2`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/library/test_joins.py tests/record/test_blob_claim_check.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/library/test_joins.py tests/record/test_blob_claim_check.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/library/test_joins.py tests/record/test_blob_claim_check.py -q`

No `mypy` command: both files are under `tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- The pytest command reports `8 passed` (5 and 3), as at `76feb96b`.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both files open, after the license header, with one plain sentence saying what they test, and every command above returns 0.

## notes

- Gap B of the review, entries 131 and 132 of the list in `DECK-chunk-1.md`. The sentence says what the file tests when pass 1 ends (deck Settled 9).
- No absolute line count is asserted: planned cards 150 and 151 are not written, so the counts they leave are not known. The assertions on lines 3 and 5 fix the top of each file instead.
- `W505` holds docstrings to 100 columns; both new lines are within it.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
