# Sprint 367 — one-sentence docstrings for `assay/oracle.py` and `assay/suite.py`

```yaml
---
id: 367
status: pending
phase: 1
pass_kind: docs
kind: finish
---
```

## scope

Replace the module docstrings of `research/assay/oracle.py` and `research/assay/suite.py` with one plain sentence each. Nothing else in either file changes.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Docstrings (rule 8)"
- `research/assay/oracle.py`
- `research/assay/suite.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Only the module docstring changes in each file; every import, name and statement stays.

## artifact contract

### Files created

- none

### Files modified

- `research/assay/oracle.py`
- `research/assay/suite.py`

### Change 1: `research/assay/oracle.py`, lines 3–20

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

### Change 2: `research/assay/suite.py`, lines 3–10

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

### Content assertions

- `grep -Fxq "\"\"\"The oracles that grade one run against a case's ground truth, from its record or a grader.\"\"\"" research/assay/oracle.py`
- `grep -Fxq '"""The suite, case and arm types that say what an assay run executes and how it is graded."""' research/assay/suite.py`

### Command exit codes

Each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/assay/oracle.py research/assay/suite.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/assay/oracle.py research/assay/suite.py`
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml research/assay/oracle.py research/assay/suite.py`
- `uv run --locked --extra dev --python 3.12 pytest research/tests/assay/test_assay_oracle.py research/tests/assay/test_assay_control_plane.py`

## observation contract

Not required: no behavior changes.

## done criteria

Each file opens with the one sentence above, and every command returns 0.

## notes

The old texts cite sprints, a design round and section marks.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Assertions and commands are runnable.
- [x] No observation contract is needed.
- [x] At most two files, one concept.
