# Sprint 165 — the assay grader-error and oracle tests open with one plain sentence

```yaml
---
id: 165
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `76feb96b`. Card 106 changes line 31 of `research/tests/assay/test_assay_grader_error_and_qualifiers.py` and leaves its docstring as quoted below; no card before this one changes `research/tests/assay/test_assay_oracle.py`.

## scope

Replace the module docstrings of `research/tests/assay/test_assay_grader_error_and_qualifiers.py` (which cites sprints 153 and 154) and `research/tests/assay/test_assay_oracle.py` (which cites sprint 2, "round-1" and "§3") with one plain sentence each, saying what the file tests. The property to check: each file's module docstring is one line, equal to the sentence below, and both files pass their 10 tests.

## prerequisites

- 106 (changes line 31 of `test_assay_grader_error_and_qualifiers.py`, `from substrate.producer.definition import Producer` to `from substrate.producer import Producer`; the file stays 136 lines and lines 3–8 are as quoted in step 1)
- Deck order: after 164.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `research/tests/assay/test_assay_grader_error_and_qualifiers.py` (136 lines after 106)
- `research/tests/assay/test_assay_oracle.py` (89 lines)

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

- `research/tests/assay/test_assay_grader_error_and_qualifiers.py`
- `research/tests/assay/test_assay_oracle.py`

### Steps

1. In `research/tests/assay/test_assay_grader_error_and_qualifiers.py`, replace lines 3–8.

   Old:

```python
"""Sprints 153 + 154 — Result.grader_error_band + ArmReport.model_ensemble_id/split_id.

Both are additive with safe defaults: existing callers unchanged. These tests lock (a) that the
fields round-trip through msgspec / dataclass construction; (b) that `build_report` stamps the
qualifiers on every ArmReport when passed; (c) that omitting them keeps existing behaviour.
"""
```

   New:

```python
"""Tests Result.grader_error_band and the ensemble and split qualifiers on each ArmReport."""
```

   The file is then 131 lines; the blank line and `from __future__ import annotations` follow unchanged.

2. In `research/tests/assay/test_assay_oracle.py`, replace lines 3–11.

   Old:

```python
"""Oracle taxonomy — Sprint 2 of the objective-validation layer.

Two Oracle classes, the split the round-1 design (docs/benchmarking/benchmarking-design-round1.md
§3) makes for honesty: a log-projection Oracle grades by reading a typed terminal value off the
inner RECORD (deterministic, replayable); an external-grader Oracle grades by running an EXTERNAL
system (run-and-observe, NOT replayable). Both tested here without a network or a container — the
log-projection path against a real deterministic topology record, the external path against a stub
grader standing in for the Docker/test-harness run.
"""
```

   New:

```python
"""Tests the log-projection and external-grader oracles and the Result they return."""
```

   The file is then 81 lines; the blank line and `from substrate.record.record_reader import read_record` follow unchanged.

### Content assertions

- `sed -n 3p research/tests/assay/test_assay_grader_error_and_qualifiers.py` prints `"""Tests Result.grader_error_band and the ensemble and split qualifiers on each ArmReport."""`.
- `sed -n 3p research/tests/assay/test_assay_oracle.py` prints `"""Tests the log-projection and external-grader oracles and the Result they return."""`.
- `test "$(wc -l < research/tests/assay/test_assay_grader_error_and_qualifiers.py)" -eq 131 && test "$(wc -l < research/tests/assay/test_assay_oracle.py)" -eq 81` returns 0.
- `sh -c "! grep -qiE 'sprint|round-1|§' research/tests/assay/test_assay_grader_error_and_qualifiers.py research/tests/assay/test_assay_oracle.py"` returns 0.
- `grep -cE '^(async )?def test_' research/tests/assay/test_assay_grader_error_and_qualifiers.py` prints `5`; the same for `research/tests/assay/test_assay_oracle.py` prints `5`.
- `head -1 research/tests/assay/test_assay_grader_error_and_qualifiers.py research/tests/assay/test_assay_oracle.py | grep -c SPDX` prints `2`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/tests/assay/test_assay_grader_error_and_qualifiers.py research/tests/assay/test_assay_oracle.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/tests/assay/test_assay_grader_error_and_qualifiers.py research/tests/assay/test_assay_oracle.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest research/tests/assay/test_assay_grader_error_and_qualifiers.py research/tests/assay/test_assay_oracle.py -q -m "not realmodel and not swebench_harness"`

No `mypy` command: both files are under `research/tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- The pytest command reports `10 passed` (5 and 5), as at `76feb96b`. No network or model is used.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both files open, after the license header, with one plain sentence saying what they test, and every command above returns 0.

## notes

- Gap B of the review, entries 23 and 24 of the list in `DECK-chunk-1.md`. The sentence says what the file tests when pass 1 ends (deck Settled 9); the sprint, round and section citations go, and so does the path `docs/benchmarking/benchmarking-design-round1.md`.
- `W505` holds docstrings to 100 columns; the new lines are 93 and 86 columns.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
