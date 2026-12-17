# Sprint 166 — the assay pre-registration and report-reproduction tests open with one plain sentence

```yaml
---
id: 166
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `76feb96b`. No card before this one changes `research/tests/assay/test_assay_preregistration.py` or `research/tests/assay/test_assay_report_reproduction.py`.

## scope

Replace the module docstrings of `research/tests/assay/test_assay_preregistration.py` (which cites sprint 151) and `research/tests/assay/test_assay_report_reproduction.py` (which cites sprint 158 and "§5") with one plain sentence each, saying what the file tests. The property to check: each file's module docstring is one line, equal to the sentence below, and both files pass their 38 tests.

## prerequisites

- none
- Deck order: after 165.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `research/tests/assay/test_assay_preregistration.py` (302 lines)
- `research/tests/assay/test_assay_report_reproduction.py` (184 lines)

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

- `research/tests/assay/test_assay_preregistration.py`
- `research/tests/assay/test_assay_report_reproduction.py`

### Steps

1. In `research/tests/assay/test_assay_preregistration.py`, replace lines 3–9.

   Old:

```python
"""Pre-registration gate for confirmatory assay runs — sprint 151.

Pins the three checks the gate enforces (presence, arms match, comparator) and the
`arms_fingerprint` canonical form. A pre-reg that trips any check must raise
`PreregistrationViolation` with a routable `reason` — the runner never sees a partial or silent
failure that would let a confirmatory run start against a stale or missing pre-reg.
"""
```

   New:

```python
"""Tests the pre-registration gate's file, arms-fingerprint, comparator and graded-rate checks."""
```

   The file is then 296 lines; the blank line and `from __future__ import annotations` follow unchanged.

2. In `research/tests/assay/test_assay_report_reproduction.py`, replace lines 3–14.

   Old:

```python
"""Repro-vs-oracle 2x2 + Cohen's kappa aggregation on ArmReport (sprint 158).

Pins the four cell counts, the raw agreement rate, and the chance-corrected kappa across the
edge cases that matter: the trusted repro (high kappa), the trivially-passing repro (high
raw agreement, kappa near zero — the exact false-positive that motivated the metric per
docs/swebench/swebench-solver-design.md §5), the "no signal" fallbacks, and the degenerate marginal
that makes kappa undefined.

Constructs `CaseResult`s directly so the test scope is the aggregation logic, not the
downstream reporting pipeline (which `test_assay_control_plane.py` and `test_assay_cells.py`
already cover end-to-end).
"""
```

   New:

```python
"""Tests the reproduction-against-oracle 2x2 table, agreement rate and Cohen's kappa per arm."""
```

   The file is then 173 lines; the blank line and `from __future__ import annotations` follow unchanged.

### Content assertions

- `sed -n 3p research/tests/assay/test_assay_preregistration.py` prints `"""Tests the pre-registration gate's file, arms-fingerprint, comparator and graded-rate checks."""`.
- `sed -n 3p research/tests/assay/test_assay_report_reproduction.py` prints `"""Tests the reproduction-against-oracle 2x2 table, agreement rate and Cohen's kappa per arm."""`.
- `test "$(wc -l < research/tests/assay/test_assay_preregistration.py)" -eq 296 && test "$(wc -l < research/tests/assay/test_assay_report_reproduction.py)" -eq 173` returns 0.
- `sh -c "! grep -qiE 'sprint|§' research/tests/assay/test_assay_preregistration.py research/tests/assay/test_assay_report_reproduction.py"` returns 0.
- `grep -cE '^(async )?def test_' research/tests/assay/test_assay_preregistration.py` prints `27`; the same for `research/tests/assay/test_assay_report_reproduction.py` prints `11`.
- `head -1 research/tests/assay/test_assay_preregistration.py research/tests/assay/test_assay_report_reproduction.py | grep -c SPDX` prints `2`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/tests/assay/test_assay_preregistration.py research/tests/assay/test_assay_report_reproduction.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/tests/assay/test_assay_preregistration.py research/tests/assay/test_assay_report_reproduction.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest research/tests/assay/test_assay_preregistration.py research/tests/assay/test_assay_report_reproduction.py -q -m "not realmodel and not swebench_harness"`

No `mypy` command: both files are under `research/tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- The pytest command reports `38 passed` (27 and 11), as at `76feb96b`. No network or model is used.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both files open, after the license header, with one plain sentence saying what they test, and every command above returns 0.

## notes

- Gap B of the review, entries 25 and 26 of the list in `DECK-chunk-1.md`. The sentence says what the file tests when pass 1 ends (deck Settled 9); the sprint and section citations go.
- `test_assay_report_reproduction.py` imports `research.tests.assay.case_results`; after card 133 removes `research/tests/__init__.py` that import still resolves (card 133's own check), and this card does not touch it.
- `W505` holds docstrings to 100 columns; the new lines are 98 and 96 columns.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
