# Sprint 371 — one-sentence docstrings for `assay/agency.py` and `assay/coding.py`

```yaml
---
id: 371
status: pending
phase: 1
pass_kind: docs
kind: finish
---
```

## scope

Replace the module docstrings of `research/assay/agency.py` and `research/assay/coding.py` with one plain sentence each. Nothing else in either file changes.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Docstrings (rule 8)"
- `research/assay/agency.py`
- `research/assay/coding.py`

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

- `research/assay/agency.py`
- `research/assay/coding.py`

### Change 1: `research/assay/agency.py`, lines 3–18

Old:

```python
"""Agency assay — score the TRAJECTORY of a tool-loop run, not the artifact (RESEARCH R-13/R-16).

SWE-bench and most coding evals grade the final artifact (does the patch pass the held-out tests).
That is structurally blind to AGENCY: did the model actually RUN its code, read the real result, and
FIX what broke — the loop that separates an agent from a code-completer. Substrate can score it
because the run record IS the trajectory: every `ToolCall` / `ToolResult` / `FinalAnswer` is a typed
event on the log. `score_agency` reads those events and returns a structured score that is
orthogonal to whether the output is correct — the fact SWE-bench cannot see (R-13).
`deepseek-v4-pro` is the clean case: artifact-plausible ("proven working") while its trajectory
shows `exit 1` twice — the artifact grade passes it, the agency grade fails it.

The label is the primary signal; the 0-100 score weights the verify loop (ran + saw exit 0 = half of
it) so a write-spin or a no-op can't score like a real verify. NB: the LIVE record view yields a
tool output as a `mappingproxy`, `read_record` as a plain `dict` — hence the `Mapping` check, not
`dict`.
"""
```

New:

```python
"""Scores a tool-loop run's trajectory: whether the model wrote, ran and fixed its code."""
```

### Change 2: `research/assay/coding.py`, lines 3–27

Old:

```python
"""The firewalled coding benchmark — the legible first measurement (review cracks 1, 2, 6).

A topology winning on a coding benchmark is the thing people already understand; this builds it to a
standard that survives scrutiny. Two corrections from the methodology review are structural here:

  - CRACK 1 — the FIREWALL. coding_flow's correction loop is fed the gate's failures, so if the gate
    the agent iterates on shares tests with the oracle that grades it, the loop is taught to the
    test and a "win" is leakage. So a CodingProblem carries TWO disjoint test sets: the DEV tests
    (the agent's gate — what it sees and iterates against) and the HELD-OUT grading tests (what the
    `coding_oracle` scores on, never shown to the agent). The candidate cannot overwrite the
    held-out tests either (fixtures win on key collision, both in the gate and here).
  - CRACK 2 — ATTRIBUTE the win to the MECHANISM, not "more attempts." The arm matrix is an ablation
    ladder: a single weak model, the weak ENSEMBLE without correction, and the full ensemble + the
    correction loop — each a delta against the control, so a gain is pinned to the specific
    structure.
  - CRACK 6 — the control is the STRONG single model (the bar to erode). The headline question is
    the TOST equivalence verdict on `full`: does orchestration around weak/free models reach the
    strong model? "equivalent" = the erosion the whole project is aiming at, measured rather than
    asserted.

The oracle is an external-grader (it runs the held-out tests in a sandbox), so it is
run-and-observe, NOT replayable, and a deterministic grader is not a valid one — partial/leaky tests
still mis-score (SWE-Bench+; crack 5). `coding_oracle` reports the held-out verdict per Case;
grader-validity (residual oracle error) is a follow-up axis, not claimed away as "ground truth".
"""
```

New:

```python
"""The firewalled coding Suite: dev tests for the loop, held-out tests for the oracle."""
```

### Content assertions

- `grep -Fxq "\"\"\"Scores a tool-loop run's trajectory: whether the model wrote, ran and fixed its code.\"\"\"" research/assay/agency.py`
- `grep -Fxq '"""The firewalled coding Suite: dev tests for the loop, held-out tests for the oracle."""' research/assay/coding.py`

### Command exit codes

Each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/assay/agency.py research/assay/coding.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/assay/agency.py research/assay/coding.py`
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml research/assay/agency.py research/assay/coding.py`
- `uv run --locked --extra dev --python 3.12 pytest research/tests/assay/test_agency.py research/tests/assay/test_assay_coding.py`

## observation contract

Not required: no behavior changes.

## done criteria

Each file opens with the one sentence above, and every command returns 0.

## notes

The old texts cite research findings by number (R-13, R-16) and review findings.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Assertions and commands are runnable.
- [x] No observation contract is needed.
- [x] At most two files, one concept.
