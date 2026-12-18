# Sprint 632 — `research/swebench/solver/__init__.py` and `research/swebench/suite.py` open with one plain sentence

```yaml
---
id: 632
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `fbddbee4`. No card before this one changes either file.

## scope

Replace the module docstrings of `research/swebench/solver/__init__.py` (lines 3–13, which say the package was "Built sprint-by-sprint under SDD (process/sprints/+)") and `research/swebench/suite.py` (lines 3–15, which cite "the Wave-0-carry discipline") with one plain sentence each, saying what the file does. The property to check: each file's module docstring is the one line below, names no sprint or wave, and the tests that import the two files pass.

## prerequisites

- none

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `research/swebench/solver/__init__.py` (45 lines)
- `research/swebench/suite.py` (265 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the docstring lines change; the imports and `__all__` of both files stay.

## artifact contract

### Files created

- none

### Files modified

- `research/swebench/solver/__init__.py`
- `research/swebench/suite.py`

### Steps

1. In `research/swebench/solver/__init__.py`, replace lines 3–13.

   Old:

```python
"""swebench_solver — a vanilla non-agentic SWE-bench solver as a Substrate topology.

Design: `docs/swebench/swebench-solver-design.md`. Two plain phases, no tool use: LOCALIZE (issue +
repo -> suspect files -> edit locations) -> REPAIR (best-of-N SEARCH/REPLACE, apply to a clone,
git diff -> candidate patch, with the best-of-N and correction loop of `agents/patterns`). Graded by
the oracle in `research/swebench/oracles.py`.

Built sprint-by-sprint under SDD (process/sprints/+). The record vocabulary is locked in
`process/signals/swebench-solver-vocabulary.md`; the SEARCH/REPLACE applier (the
measurement-critical component) is `applier.py`.
"""
```

   New:

```python
"""The SWE-bench solver's record types, re-exported from `records.py`."""
```

   Line 4 stays blank and line 5 is then `from __future__ import annotations`. The file is then 35 lines.

2. In `research/swebench/suite.py`, replace lines 3–15.

   Old:

```python
"""The SWE-bench Adapter + Suite — wire substrate topologies as Arms over real SWE-bench instances.

The assay harness (suite.py / run.py / report.py / oracle.py) is generic and already proven by the
firewalled coding benchmark (coding.py). This is the SWE-bench analog: a `Case` per instance, an Arm
matrix of topologies, and the record-grading `swebench_record_oracle`. The Adapter does the per-case
setup the session's `research/scripts/solve_instance.py` did by hand — clone the repo at
base_commit, discover the canonical test modules, build the firewall-clean regression command, and
run the base suite ONCE for the passed-at-base set — and packs PRIMITIVES into `Case.payload` so
each Arm's `build(case)` reconstructs the runner + regression planner without redoing the I/O. Every
Arm on a Case consumes the IDENTICAL payload (the Wave-0-carry discipline); the firewall lives here
(the held-out test_patch/FAIL_TO_PASS never enter the payload — `exclude` carries only test_patch
FILE PATHS, used to drop issue-related tests, disclosed).
"""
```

   New:

```python
"""Prepares a SWE-bench instance as an assay Case and builds the SWE-bench Suites."""
```

   Line 4 stays blank and line 5 is then `from __future__ import annotations`. The file is then 253 lines.

### Content assertions

- `sed -n 3p research/swebench/solver/__init__.py` prints this line:

```text
"""The SWE-bench solver's record types, re-exported from `records.py`."""
```

- `sed -n 3p research/swebench/suite.py` prints `"""Prepares a SWE-bench instance as an assay Case and builds the SWE-bench Suites."""`.
- `test "$(wc -l < research/swebench/solver/__init__.py | tr -d ' ')" = 35 && test "$(wc -l < research/swebench/suite.py | tr -d ' ')" = 253` returns 0.
- `sh -c "! grep -qiE 'sprint|wave' research/swebench/solver/__init__.py research/swebench/suite.py"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/swebench/solver/__init__.py research/swebench/suite.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/swebench/solver/__init__.py research/swebench/suite.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest research/tests/swebench/test_assay_swebench_suite.py research/tests/swebench/test_solve_and_grade_arm_and_suite.py research/tests/swebench/test_grade_producer.py research/tests/swebench/solver/test_container_events.py research/tests/swebench/solver/test_swebench_solver.py -q -m "not realmodel and not swebench_harness"`

No `mypy` command: the files are under `research/`.

## observation contract

- The pytest command passes as at `fbddbee4`. Every module under `research/swebench/solver/` loads the package `__init__.py` first; the first four files import `research.swebench.suite`.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Each file's docstring is the one sentence above, and every command above returns 0.

## notes

- Inventory: `DECK-chunk-2-remaining.md`, group 4, rows G4-7 and G4-8. The gap-B search of `DECK-chunk-1.md` asked for a number after "sprint" and "wave"; "sprint-by-sprint" and "Wave-0-carry" escaped it.
- `research/swebench/solver/__init__.py` holds imports and an `__all__`, so it is not an empty file; the new sentence states what it exports. Old paragraphs go (chunk 1 Settled 9).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
