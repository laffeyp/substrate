# Sprint 666 — `research/assay/coding.py` and `research/assay/statistics.py` open with one plain sentence

```yaml
---
id: 666
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `fbddbee4`. No card changes either file.

## scope

Replace the module docstrings of `research/assay/coding.py` (lines 3–27, which cite "review cracks 1, 2, 6" and "crack 5") and `research/assay/statistics.py` (lines 3–25, which cite "external-review folds" and "crack 4" and "crack 3") with one plain sentence each, saying what the file holds. The property to check: each file's module docstring is the one line below, cites no review crack, and the tests that import the two modules pass.

## prerequisites

- none

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `research/assay/coding.py` (169 lines)
- `research/assay/statistics.py` (231 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the docstring lines change; no code changes.

## artifact contract

### Files created

- none

### Files modified

- `research/assay/coding.py`
- `research/assay/statistics.py`

### Steps

1. In `research/assay/coding.py`, replace lines 3–27 (25 lines, from `"""The firewalled coding benchmark — the legible first measurement (review cracks 1, 2, 6).` to the closing `"""`) with this line:

```python
"""The firewalled coding Suite: dev tests for the loop, held-out tests for the oracle."""
```

   Line 4 is then blank and line 5 `from __future__ import annotations`. The file is then 145 lines.

2. In `research/assay/statistics.py`, replace lines 3–25 (23 lines, from `"""Corrected statistics for the assay Report (external-review folds).` to the closing `"""`) with this line:

```python
"""Assay statistics: pass^k, a paired bootstrap interval, equivalence verdicts and BH-FDR."""
```

   Line 4 is then blank and line 5 `from __future__ import annotations`. The file is then 209 lines.

### Content assertions

- `sed -n 3p research/assay/coding.py` prints `"""The firewalled coding Suite: dev tests for the loop, held-out tests for the oracle."""`.
- `sed -n 3p research/assay/statistics.py` prints `"""Assay statistics: pass^k, a paired bootstrap interval, equivalence verdicts and BH-FDR."""`.
- `test -z "$(sed -n 4p research/assay/coding.py)" && test -z "$(sed -n 4p research/assay/statistics.py)"` returns 0.
- `test "$(wc -l < research/assay/coding.py | tr -d ' ')" = 145 && test "$(wc -l < research/assay/statistics.py | tr -d ' ')" = 209` returns 0.
- `sh -c "! grep -niE 'crack|external-review' research/assay/coding.py research/assay/statistics.py"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/assay/coding.py research/assay/statistics.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/assay/coding.py research/assay/statistics.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest research/tests/assay/test_assay_coding.py research/tests/assay/test_coding_problems.py research/tests/assay/test_assay_cells.py research/tests/assay/test_assay_stats.py -q -m "not realmodel and not swebench_harness"`

No `mypy` command: the files are under `research/`.

## observation contract

- The pytest command passes as at `fbddbee4`. The first three files import `research.assay.coding` (directly or through `research.assay.cells` and `research.assay.coding_problems`); the last imports `research.assay.statistics`.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Each file opens, after its licence header, with the one sentence above, and every command above returns 0.

## notes

- Inventory: `DECK-chunk-2-remaining.md`, rows B-9 and B-10 (docstrings that cite review findings by number, deck Settled G3). The S3 search of this deck matched none of "crack N", "external-review" or "lens audit"; the reviewer found them. Old paragraphs go (chunk 1 Settled 9).
- Each sentence is under 100 columns (`W505`).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
