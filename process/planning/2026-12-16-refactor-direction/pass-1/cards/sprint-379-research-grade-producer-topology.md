# Sprint 379 — one-sentence docstrings for `swebench/grade_producer.py` and `swebench/solve_and_grade.py`

```yaml
---
id: 379
status: pending
phase: 1
pass_kind: docs
kind: finish
---
```

## scope

Replace the module docstrings of `research/swebench/grade_producer.py` and `research/swebench/solve_and_grade.py` with one plain sentence each. Nothing else in either file changes.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Docstrings (rule 8)"
- `research/swebench/grade_producer.py`
- `research/swebench/solve_and_grade.py`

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

- `research/swebench/grade_producer.py`
- `research/swebench/solve_and_grade.py`

### Change 1: `research/swebench/grade_producer.py`, lines 3–17

Old:

```python
"""Grade producer factory — Sprint 195 (roadmap v2 S6, part 1 of 2).

A substrate producer that wraps `assay/swebench.py::run_swebench_one` and emits a single
`GradeResult` event onto the run's bus after the harness call terminates. Consumers wire
this producer via a trigger on `SelectedPatch` so the topology's own record carries the
grade rather than an external oracle running Docker after the fact.

`run_swebench_one` is a blocking subprocess call (Sprint 193 already emits typed harness
events to stderr for the boundary). The producer runs the blocking call via
`asyncio.to_thread` so the topology's event loop stays live during grade wall-clock.

Consumer sprint (Sprint 196) wires this producer into `swebench_solve_and_grade_topology`
and adds `SwebenchLogProjectionOracle` reading `GradeResult`. This sprint lands the
primitive; Sprint 196 lands the live consumer per WORKING_AGREEMENT § Primitive-plus-consumer.
"""
```

New:

```python
"""A Producer and Trigger that grade a SelectedPatch with the SWE-bench harness."""
```

### Change 2: `research/swebench/solve_and_grade.py`, lines 3–8

Old:

```python
"""The solve-and-grade topology: the swebench solver plus a grade producer on its SelectedPatch.

An evaluation composition, so it lives in assay with the grade producer it adds (it sat in
`topologies/swebench_solver`, which then imported assay while assay imported the solver, a package
cycle).
"""
```

New:

```python
"""The solve-and-grade topology: the swebench solver plus a grade producer on its SelectedPatch."""
```

### Content assertions

- `grep -Fxq '"""A Producer and Trigger that grade a SelectedPatch with the SWE-bench harness."""' research/swebench/grade_producer.py`
- `grep -Fxq '"""The solve-and-grade topology: the swebench solver plus a grade producer on its SelectedPatch."""' research/swebench/solve_and_grade.py`

### Command exit codes

Each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/swebench/grade_producer.py research/swebench/solve_and_grade.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/swebench/grade_producer.py research/swebench/solve_and_grade.py`
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml research/swebench/grade_producer.py research/swebench/solve_and_grade.py`
- `uv run --locked --extra dev --python 3.12 pytest research/tests/swebench/test_grade_producer.py research/tests/swebench/test_solve_and_grade_topology.py`

## observation contract

Not required: no behavior changes.

## done criteria

Each file opens with the one sentence above, and every command returns 0.

## notes

The old text of `grade_producer.py` cites three sprints, in four places, and `assay/swebench.py`, which does not exist; that of `solve_and_grade.py` tells where the module used to live.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Assertions and commands are runnable.
- [x] No observation contract is needed.
- [x] At most two files, one concept.
