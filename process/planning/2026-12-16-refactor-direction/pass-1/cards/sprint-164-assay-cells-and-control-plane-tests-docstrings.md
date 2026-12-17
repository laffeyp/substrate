# Sprint 164 — the assay cells and control-plane tests open with one plain sentence

```yaml
---
id: 164
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `76feb96b`. Card 106 changes line 34 of `research/tests/assay/test_assay_control_plane.py` and leaves its docstring as quoted below; no card before this one changes `research/tests/assay/test_assay_cells.py`.

## scope

Replace the module docstrings of `research/tests/assay/test_assay_cells.py` (which cites sprints 144a and 152) and `research/tests/assay/test_assay_control_plane.py` (which cites sprints 3 and 4) with one plain sentence each, saying what the file tests. The property to check: each file's module docstring is one line, equal to the sentence below, and both files pass their 22 tests.

## prerequisites

- 106 (changes line 34 of `test_assay_control_plane.py`, `from substrate.producer.definition import Producer` to `from substrate.producer import Producer`; the file stays 163 lines and lines 3–11 are as quoted in step 2)
- Deck order: after 163.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `research/tests/assay/test_assay_cells.py` (366 lines)
- `research/tests/assay/test_assay_control_plane.py` (163 lines after 106)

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

- `research/tests/assay/test_assay_cells.py`
- `research/tests/assay/test_assay_control_plane.py`

### Steps

1. In `research/tests/assay/test_assay_cells.py`, replace lines 3–11.

   Old:

```python
"""Cells-file reconstruction — sprint 152 `assay_kind` dispatch.

Pins the two branches of `suite_from_meta`: the pre-152 `"coding"` shape reads exactly as it did
(so any pre-152 cells file — none carried `assay_kind` — still reads coding-style), and the new
`"swebench"` shape reconstructs a Suite from the `.cases.json` sidecar that
`research/scripts/assay_swebench_confirmatory.py` writes (sprint 144a gap #7). An unknown
`assay_kind` raises rather than silently coding-parsing SWE-bench data — the signal-not-guess
posture the vocab-as-contract discipline requires.
"""
```

   New:

```python
"""Tests that a cells file rebuilds its suite and report for the coding and SWE-bench kinds."""
```

   The file is then 358 lines; the blank line and `from __future__ import annotations` follow unchanged.

2. In `research/tests/assay/test_assay_control_plane.py`, replace lines 3–11.

   Old:

```python
"""The assay control plane + control-ran guard + paired Report — Sprints 3 & 4.

End-to-end and deterministic, no network: two Arms (a baseline that always answers "20" and a full
Arm that answers each Case's ground truth) run over two Cases through `run_suite`, and
`build_report` produces the paired comparison. The arms emit a ModelUsage (via the metered seam,
with a deterministic stand-in) so the per-dimension usage aggregation is exercised too. The
conformance guard's three states and the delta-gating (no control -> no delta number) are tested
directly.
"""
```

   New:

```python
"""Tests run_suite, the control-ran check and the paired report on two deterministic arms."""
```

   The file is then 155 lines; the blank line and `import pytest` follow unchanged.

### Content assertions

- `sed -n 3p research/tests/assay/test_assay_cells.py` prints `"""Tests that a cells file rebuilds its suite and report for the coding and SWE-bench kinds."""`.
- `sed -n 3p research/tests/assay/test_assay_control_plane.py` prints `"""Tests run_suite, the control-ran check and the paired report on two deterministic arms."""`.
- `test "$(wc -l < research/tests/assay/test_assay_cells.py)" -eq 358 && test "$(wc -l < research/tests/assay/test_assay_control_plane.py)" -eq 155` returns 0.
- `sh -c "! grep -qiE 'sprint' research/tests/assay/test_assay_cells.py research/tests/assay/test_assay_control_plane.py"` returns 0.
- `grep -cE '^(async )?def test_' research/tests/assay/test_assay_cells.py` prints `17`; the same for `research/tests/assay/test_assay_control_plane.py` prints `5`.
- `head -1 research/tests/assay/test_assay_cells.py research/tests/assay/test_assay_control_plane.py | grep -c SPDX` prints `2`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/tests/assay/test_assay_cells.py research/tests/assay/test_assay_control_plane.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/tests/assay/test_assay_cells.py research/tests/assay/test_assay_control_plane.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest research/tests/assay/test_assay_cells.py research/tests/assay/test_assay_control_plane.py -q -m "not realmodel and not swebench_harness"`

No `mypy` command: both files are under `research/tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- The pytest command reports `22 passed` (17 and 5), as at `76feb96b`. No network or model is used.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both files open, after the license header, with one plain sentence saying what they test, and every command above returns 0.

## notes

- Gap B of the review, entries 21 and 22 of the list in `DECK-chunk-1.md`. The sentence says what the file tests when pass 1 ends (deck Settled 9); the sprint citations go.
- `W505` holds docstrings to 100 columns; the new lines are 95 and 93 columns.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
