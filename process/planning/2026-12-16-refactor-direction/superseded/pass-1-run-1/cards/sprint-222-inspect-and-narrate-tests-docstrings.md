# Sprint 222 — the inspect and narrate tests open with one plain sentence

```yaml
---
id: 222
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `76feb96b`. Card 099 changes import lines of `tests/record/test_inspect.py` (320 lines kept) and leaves its docstring as quoted below; no card before this one changes `tests/record/test_narrate.py`.

## scope

Replace the module docstrings of `tests/record/test_inspect.py` (which cites technical §14 and conformance checks 11–13) and `tests/record/test_narrate.py` (which cites Wave 14) with one plain sentence each, saying what the file tests. The property to check: each file's module docstring is one line, equal to the sentence below, and both files pass their 39 tests.

## prerequisites

- 099 (`test_inspect.py` stays 320 lines; lines 3–6 are as quoted in step 1)
- Deck order: after 221.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/record/test_inspect.py` (320 lines)
- `tests/record/test_narrate.py` (300 lines)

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

- `tests/record/test_inspect.py`
- `tests/record/test_narrate.py`

### Steps

1. In `tests/record/test_inspect.py`, replace lines 3–6.

   Old:

```python
"""Inspection / provenance / divergence tests (technical §14).

Close conformance check 11 (provenance closure — no dangling ProducerIds),
check 12 (view-at fidelity), check 13 (divergence localization)."""
```

   New:

```python
"""Tests provenance, `view_at`, `decisions_between` and first divergence over run records."""
```

   The file is then 317 lines; the blank line and `from enum import StrEnum` follow unchanged.

2. In `tests/record/test_narrate.py`, replace lines 3–10.

   Old:

```python
"""Narration projection tests (Wave 14).

Narration is a pure, deterministic, read-only projection over a run record: same log ->
same prose, no mutation, no wall-clock leakage. These tests pin (a) the lifecycle-noise
suppression contract, (b) the per-kind beat renderings (including every authoring
failure), (c) the summary tally, and (d) that it accepts both a root path and an iterable
of envelopes — the inspect-surface contract.
"""
```

   New:

```python
"""Tests the narration projection that renders a run record as lines of prose."""
```

   The file is then 293 lines; the blank line and `from substrate.record.record_reader import read_record` follow unchanged.

### Content assertions

- `sed -n 3p tests/record/test_inspect.py` prints `"""Tests provenance, `view_at`, `decisions_between` and first divergence over run records."""`.
- `sed -n 3p tests/record/test_narrate.py` prints `"""Tests the narration projection that renders a run record as lines of prose."""`.
- `test "$(wc -l < tests/record/test_inspect.py)" -eq 317 && test "$(wc -l < tests/record/test_narrate.py)" -eq 293` returns 0.
- `sh -c "! grep -qiE '§|wave|conformance check' tests/record/test_inspect.py tests/record/test_narrate.py"` returns 0.
- `head -1 tests/record/test_inspect.py tests/record/test_narrate.py | grep -c SPDX` prints `2`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/record/test_inspect.py tests/record/test_narrate.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/record/test_inspect.py tests/record/test_narrate.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/record/test_inspect.py tests/record/test_narrate.py -q`

No `mypy` command: both files are under `tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- The pytest command reports `39 passed` (16 and 23), as at `76feb96b`.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both files open, after the license header, with one plain sentence saying what they test, and every command above returns 0.

## notes

- Gap B of the review, entries 137 and 138 of the list in `DECK-chunk-1.md`. The sentence says what the file tests when pass 1 ends (deck Settled 9).
- `W505` holds docstrings to 100 columns; both new lines are within it.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
