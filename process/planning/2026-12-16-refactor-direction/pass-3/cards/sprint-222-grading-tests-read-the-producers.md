---
id: 222
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 222 — the solve-and-grade tests read the Topology's Producers

## scope

`research/tests/swebench/test_solve_and_grade_arm_and_suite.py` and `research/tests/swebench/test_solve_and_grade_topology.py` read what the grader emits from the Topology's Producers. No file under `research/` then calls `to_registration()`.

## prerequisites

- 131 (creates `topology/topology.py`)
- 221 (moves the other two files)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/topology/topology.py`
- `research/swebench/grade_producer.py`, `grade_piece`
- `research/tests/swebench/test_solve_and_grade_arm_and_suite.py`
- `research/tests/swebench/test_solve_and_grade_topology.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No test is removed or renamed.

## artifact contract

### Files created

- none

### Files modified

- `research/tests/swebench/test_solve_and_grade_arm_and_suite.py`
- `research/tests/swebench/test_solve_and_grade_topology.py`

### Edits

**`research/tests/swebench/test_solve_and_grade_arm_and_suite.py`**, lines 79–82. Old:

```python
    topo = arm.build(case)
    kinds = topo.to_registration().producer_kinds
    assert "grader" in kinds, f"expected 'grader' producer kind; got {sorted(kinds)}"
    assert "GradeResult" in kinds["grader"].schemas
```

New:

```python
    topo = arm.build(case)
    emitted = {producer.kind: producer.emits for producer in topo.producers}
    assert "grader" in emitted, f"expected 'grader' producer kind; got {sorted(emitted)}"
    assert "GradeResult" in {event_type.__name__ for event_type in emitted["grader"]}
```

**`research/tests/swebench/test_solve_and_grade_topology.py`**, lines 42–47. Old:

```python
    reg = topo.to_registration()

    kinds = reg.producer_kinds
    assert "grader" in kinds, f"expected 'grader' producer_kind; got {sorted(kinds)}"
    grader_reg = kinds["grader"]
    assert "GradeResult" in grader_reg.schemas
```

New:

```python

    emitted = {producer.kind: producer.emits for producer in topo.producers}
    assert "grader" in emitted, f"expected 'grader' producer kind; got {sorted(emitted)}"
    assert "GradeResult" in {event_type.__name__ for event_type in emitted["grader"]}
```

### Content assertions

- `sh -c '! git grep -n "to_registration" -- research'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check research/tests/swebench/test_solve_and_grade_arm_and_suite.py research/tests/swebench/test_solve_and_grade_topology.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check research/tests/swebench/test_solve_and_grade_arm_and_suite.py research/tests/swebench/test_solve_and_grade_topology.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest research/tests/swebench/test_solve_and_grade_arm_and_suite.py research/tests/swebench/test_solve_and_grade_topology.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 21: the tests read the Topology that the builder returns.

## done criteria

No file under `research/` calls `to_registration()`.

## notes

Both files import what they test inside each test, so they compare the event type by its name and import nothing more.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
