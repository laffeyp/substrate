# Sprint 155 — the assay oracle and report modules open with one plain sentence

```yaml
---
id: 155
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `76feb96b`. No card before this one changes `research/assay/oracle.py` or `research/assay/report.py`.

## scope

Replace the module docstrings of `research/assay/oracle.py` (which cites "round-1", sprint 2 and "§3") and `research/assay/report.py` (which cites sprints 3 and 4 and "§4.6") with one plain sentence each, saying what the file does. The property to check: each file's module docstring is one line, equal to the sentence below, and the tests that import the two modules pass.

## prerequisites

- none
- Deck order: after 154.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `research/assay/oracle.py` (108 lines)
- `research/assay/report.py` (341 lines)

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

- `research/assay/oracle.py`
- `research/assay/report.py`

### Steps

1. In `research/assay/oracle.py`, replace lines 3–20.

   Old:

```python
"""The Oracle taxonomy — Sprint 2 of the objective-validation ("assay") layer.

An Oracle grades ONE inner run (an Arm's run on a Case) against that Case's ground truth and returns
a typed Result. The round-1 design (docs/benchmarking/benchmarking-design-round1.md §3) splits
Oracles into two classes, and the split is load-bearing for honesty:

  - LogProjectionOracle — grades by reading a typed terminal-state value off the inner RECORD and
    comparing it to ground truth. No external system runs; the record IS the evidence, so the grade
    re-derives identically on replay. replayable=True.
  - ExternalGraderOracle — grades by running an EXTERNAL system (a test harness, a Docker image, a
    benchmark DB) against the run's output, then recording its verdict. The truth source is an
    external, non-deterministic process (exactly coding_flow's gate), so the grade is a real
    measurement captured ONCE: replay reproduces the orchestration, not this verdict.
    replayable=False.

The `replayable` flag rides on every Result so a reader can never mistake a run-and-observe grade
for a reproducible one — the honesty the design demands, enforced in the data rather than a comment.
"""
```

   New:

```python
"""The oracles that grade one run against a case's ground truth, from its record or a grader."""
```

   The file is then 91 lines; the blank line and `from __future__ import annotations` follow unchanged.

2. In `research/assay/report.py`, replace lines 3–21, the module docstring, from the opening line

```python
"""Report + paired statistics — Sprint 4 output.
```

   to the closing `"""` on its own line at line 21 (the line before it ends `cross-check. The bootstrap is seeded, so the Report is REPEATABLE (same results -> same CI).`), with this one line:

```python
"""Builds a suite's per-arm report: pass rates, usage, and paired statistics against control."""
```

   The file is then 323 lines; the blank line and `import math` follow unchanged.

### Content assertions

- `sed -n 3p research/assay/oracle.py` prints `"""The oracles that grade one run against a case's ground truth, from its record or a grader."""`.
- `sed -n 3p research/assay/report.py` prints `"""Builds a suite's per-arm report: pass rates, usage, and paired statistics against control."""`.
- `test "$(wc -l < research/assay/oracle.py)" -eq 91 && test "$(wc -l < research/assay/report.py)" -eq 323` returns 0.
- `sh -c "! grep -qiE 'sprint|round-1|§' research/assay/oracle.py research/assay/report.py"` returns 0.
- `head -1 research/assay/oracle.py research/assay/report.py | grep -c SPDX` prints `2`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/assay/oracle.py research/assay/report.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/assay/oracle.py research/assay/report.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest research/tests/assay/test_assay_oracle.py research/tests/assay/test_assay_coding.py research/tests/assay/test_assay_grader_error_and_qualifiers.py research/tests/assay/test_assay_report_arm_fields.py research/tests/assay/test_run_suite_with_salvage.py research/tests/assay/test_assay_report_reproduction.py research/tests/assay/test_assay_report_unpublishable.py research/tests/assay/test_assay_stats.py research/tests/swebench/test_assay_swebench.py research/tests/swebench/test_solve_and_grade_topology.py -q -m "not realmodel and not swebench_harness"`

No `mypy` command: both files are under `research/`, and `mypy` checks `src/substrate` only.

## observation contract

- The pytest command reports `97 passed`, as at `76feb96b`. These are the test files that import `research.assay.oracle` or `research.assay.report`; `research/tests/assay/case_results.py`, a helper, imports `oracle` and is loaded by `test_assay_report_reproduction.py`.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both files open, after the license header, with one plain sentence saying what they do, and every command above returns 0.

## notes

- Gap B of the review, entries 3 and 4 of the list in `DECK-chunk-1.md`. The sentence says what the file does when pass 1 ends (deck Settled 9); the sprint, round and section citations go, and so does the path `docs/benchmarking/benchmarking-design-round1.md`.
- The `replayable` flag and the two oracle classes the old text explained stay visible in the code (`Result.replayable`, `LOG_PROJECTION`, `EXTERNAL_GRADER`).
- `W505` holds docstrings to 100 columns; both new lines are 96 columns.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
