# Sprint 380 — one-sentence docstrings for `swebench/suite.py` and `swebench/workspace.py`

```yaml
---
id: 380
status: pending
phase: 1
pass_kind: docs
kind: finish
---
```

## scope

Replace the module docstrings of `research/swebench/suite.py` and `research/swebench/workspace.py` with one plain sentence each. Nothing else in either file changes.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Docstrings (rule 8)"
- `research/swebench/suite.py`
- `research/swebench/workspace.py`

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

- `research/swebench/suite.py`
- `research/swebench/workspace.py`

### Change 1: `research/swebench/suite.py`, lines 3–15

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

### Change 2: `research/swebench/workspace.py`, lines 3–24

Old:

```python
"""The SWE-bench workspace adapter — turn ANY topology's edits to a repo checkout into a
model_patch.

This is the whole bridge between "a topology that codes" and SWE-bench: the topology changes a
checkout of the repo at base_commit (however it codes), and `git diff` of the checkout IS the patch
the official grader runs. It is environment-independent — the official harness (`run_swebench`)
applies the diff in its OWN fresh container, so the diff STRING is the only thing that crosses the
boundary. Two backends fill the workspace and both end here at `workspace_diff`: a host clone
(`host_clone`, this module) and a live instance container (later). The topology never needs to know
anything about SWE-bench.

DROP THE GRADE'S TEST FILES (the sharp gotcha + the inflation guard): the grader re-applies the
held-out `test_patch` ON TOP of the model_patch and re-runs the graded tests. A topology's edit to a
graded test file is BANNED two ways: (1) a file `test_patch` also touches collides at apply time →
false not-resolved;
(2) a file holding a graded test could be WEAKENED → a false resolve. The SEMANTIC drop set is the
    files
`test_patch` touches (`graded_test_files`); a name-based `is_test_file` is a backstop for
pre-existing test files the model shouldn't touch (incl. Django's bare `tests.py`). Build/config
edits are KEPT — a real fix may legitimately touch setup.py/pyproject. Dropping only ever DEFLATES a
patch, never fakes one.
"""
```

New:

```python
"""Clones a repo at a base commit and turns edits to it into a patch without test files."""
```

### Content assertions

- `grep -Fxq '"""Prepares a SWE-bench instance as an assay Case and builds the SWE-bench Suites."""' research/swebench/suite.py`
- `grep -Fxq '"""Clones a repo at a base commit and turns edits to it into a patch without test files."""' research/swebench/workspace.py`

### Command exit codes

Each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/swebench/suite.py research/swebench/workspace.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/swebench/suite.py research/swebench/workspace.py`
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml research/swebench/suite.py research/swebench/workspace.py`
- `uv run --locked --extra dev --python 3.12 pytest research/tests/swebench/test_assay_swebench_suite.py research/tests/swebench/test_repo_clone_events.py research/tests/swebench/test_assay_swebench_workspace.py`

## observation contract

Not required: no behavior changes.

## done criteria

Each file opens with the one sentence above, and every command returns 0.

## notes

The old text of `suite.py` cites a wave. The first line of `workspace.py` breaks in the middle of its sentence.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Assertions and commands are runnable.
- [x] No observation contract is needed.
- [x] At most two files, one concept.
