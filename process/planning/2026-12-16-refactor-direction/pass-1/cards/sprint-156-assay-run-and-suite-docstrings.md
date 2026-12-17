# Sprint 156 — the assay run and suite modules open with one plain sentence

```yaml
---
id: 156
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `76feb96b`. No card before this one changes `research/assay/run.py` or `research/assay/suite.py`.

## scope

Replace the module docstrings of `research/assay/run.py` (which cites sprints 1, 4, 199 and 199b, "§A1", "§A5" and "§8.3") and `research/assay/suite.py` (which cites sprint 4 and "§4.2/4.3") with one plain sentence each, saying what the file does. The property to check: each file's module docstring is one line, equal to the sentence below, and the tests that import the two modules pass.

## prerequisites

- none
- Deck order: after 155.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `research/assay/run.py` (276 lines)
- `research/assay/suite.py` (88 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Lines 1–2, the license header, are not changed in either file. Neither file has a NOTE comment.
- Only the docstring lines below change; no line of code changes. No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `research/assay/run.py`
- `research/assay/suite.py`

### Steps

1. In `research/assay/run.py`, replace lines 3–24, the module docstring, from the opening line

```python
"""The control plane — run each Arm on each Case, grade, collect (Sprint 4 execution).
```

   to the closing `"""` on its own line at line 24 (the line before it is `runner around `run_suite_with_salvage`, cutting it from 1045 lines to ~350.`), with this one line:

```python
"""Runs each arm of a suite on each case, grades the record, and collects the per-cell results."""
```

   The file is then 255 lines; the blank line and `from __future__ import annotations` follow unchanged.

2. In `research/assay/suite.py`, replace lines 3–10.

   Old:

```python
"""Suite / Case / Arm — what an assay run executes (Sprint 4 inputs).

A Suite is the PRE-REGISTERED benchmark: a frozen Case set, the Arm matrix (the control comparison),
the Oracle that grades every Case, the control Arm the paired comparison is measured against, and
the single pre-registered primary endpoint + the published null-acceptance rule. Pre-registration is
the anti-cherry-pick discipline (design §4.2/4.3): the Cases and the headline are fixed before any
run, so neither the task set nor the metric can be chosen after seeing results.
"""
```

   New:

```python
"""The suite, case and arm types that say what an assay run executes and how it is graded."""
```

   The file is then 81 lines; the blank line and `from __future__ import annotations` follow unchanged.

### Content assertions

- `sed -n 3p research/assay/run.py` prints `"""Runs each arm of a suite on each case, grades the record, and collects the per-cell results."""`.
- `sed -n 3p research/assay/suite.py` prints `"""The suite, case and arm types that say what an assay run executes and how it is graded."""`.
- `test "$(wc -l < research/assay/run.py)" -eq 255 && test "$(wc -l < research/assay/suite.py)" -eq 81` returns 0.
- `sh -c "! grep -qiE 'sprint|§' research/assay/run.py research/assay/suite.py"` returns 0.
- `head -1 research/assay/run.py research/assay/suite.py | grep -c SPDX` prints `2`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/assay/run.py research/assay/suite.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/assay/run.py research/assay/suite.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest research/tests/assay/test_assay_report_arm_fields.py research/tests/assay/test_assay_report_reproduction.py research/tests/assay/test_run_suite_with_salvage.py research/tests/assay/test_assay_preregistration.py research/tests/swebench/test_assay_swebench_matrix.py research/tests/swebench/test_assay_swebench_suite.py research/tests/swebench/test_container_solve_and_grade_arm.py research/tests/swebench/test_solve_and_grade_arm_and_suite.py -q -m "not realmodel and not swebench_harness"`

No `mypy` command: both files are under `research/`, and `mypy` checks `src/substrate` only.

## observation contract

- The pytest command reports `73 passed`, as at `76feb96b`. These are the test files that import `research.assay.run` or `research.assay.suite`.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both files open, after the license header, with one plain sentence saying what they do, and every command above returns 0.

## notes

- Gap B of the review, entries 5 and 6 of the list in `DECK-chunk-1.md`. The sentence says what the file does when pass 1 ends (deck Settled 9); the sprint and section citations go, and so does the history of the confirmatory runner's length.
- `W505` holds docstrings to 100 columns; the new lines are 98 and 93 columns.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
