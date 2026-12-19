---
id: 221
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 221 — the benchmark's arm tests read the Topology's parts

## scope

`research/tests/swebench/test_assay_swebench_matrix.py` and `research/tests/swebench/test_container_solve_and_grade_arm.py` read Producers, Triggers and the TerminationPolicy from the Topology an arm builds, and call no `to_registration()`.

## prerequisites

- 066 (gives a Trigger its `kinds`)
- 132 (gives the Topology its `termination_policy`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/topology/topology.py`
- `research/tests/swebench/test_assay_swebench_matrix.py`
- `research/tests/swebench/test_container_solve_and_grade_arm.py`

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

- `research/tests/swebench/test_assay_swebench_matrix.py`
- `research/tests/swebench/test_container_solve_and_grade_arm.py`

### Edits

**`research/tests/swebench/test_assay_swebench_matrix.py`**, lines 108–110. Old:

```python
        topo = arm.build(case)
        kinds = list(topo.to_registration().producer_kinds)
        assert "select_exec" not in kinds, (
```

New:

```python
        topo = arm.build(case)
        kinds = [producer.kind for producer in topo.producers]
        assert "select_exec" not in kinds, (
```

**`research/tests/swebench/test_assay_swebench_matrix.py`**, lines 119–121. Old:

```python
    topo = arm.build(case)
    kinds = list(topo.to_registration().producer_kinds)
    assert kinds == ["solve"], (
```

New:

```python
    topo = arm.build(case)
    kinds = [producer.kind for producer in topo.producers]
    assert kinds == ["solve"], (
```

**`research/tests/swebench/test_container_solve_and_grade_arm.py`**, lines 7–12. Old:

```python
from pathlib import Path
from research.assay.suite import Case
from research.swebench.matrix import (
    _backend_topology_with_grade,
    container_solve_and_grade_arm,
)
```

New:

```python
from pathlib import Path
from research.assay.suite import Case
from research.swebench.matrix import (
    _backend_topology_with_grade,
    container_solve_and_grade_arm,
)
from research.swebench.solver.records import GradeResult, SelectedPatch
from substrate import Once
```

**`research/tests/swebench/test_container_solve_and_grade_arm.py`**, lines 29–33 before the edit above. Old:

```python
    kinds = topo.to_registration().producer_kinds
    assert "solve" in kinds, "solve producer missing"
    assert "grader" in kinds, "grader producer missing"
    assert list(kinds["solve"].schemas) == ["SelectedPatch"]
    assert list(kinds["grader"].schemas) == ["GradeResult"]
```

New:

```python
    emitted = {producer.kind: producer.emits for producer in topo.producers}
    assert "solve" in emitted, "solve producer missing"
    assert "grader" in emitted, "grader producer missing"
    assert emitted["solve"] == (SelectedPatch,)
    assert emitted["grader"] == (GradeResult,)
```

**`research/tests/swebench/test_container_solve_and_grade_arm.py`**, lines 46–50 before the edits above. Old:

```python
    triggers = topo.to_registration().triggers
    grade_triggers = [t for t in triggers if t.starts == "grader"]
    assert len(grade_triggers) == 1, f"expected one grade trigger; got {triggers}"
    assert "SelectedPatch" in grade_triggers[0].subscription.kinds
    assert type(grade_triggers[0].policy).__name__ == "Once"
```

New:

```python
    grade_triggers = [t for t in topo.triggers if t.start.kind == "grader"]
    assert len(grade_triggers) == 1, f"expected one grade trigger; got {topo.triggers}"
    assert "SelectedPatch" in grade_triggers[0].kinds
    assert isinstance(grade_triggers[0].policy, Once)
```

**`research/tests/swebench/test_container_solve_and_grade_arm.py`**, lines 63–64 before the edits above. Old:

```python
    termination = topo.to_registration().termination
    termination_str = getattr(termination, "name", repr(termination))
```

New:

```python
    termination_str = topo.termination_policy.name
```

**`research/tests/swebench/test_container_solve_and_grade_arm.py`**, lines 90–96 before the edits above. Old:

```python
    reg = topo.to_registration()
    assert "grader" in reg.producer_kinds, (
        "container_solve_and_grade_arm must build a topology declaring the grader kind — "
        "otherwise it cannot join SWEBENCH_ARMS=solve_and_grade mode."
    )
    assert "solve" in reg.producer_kinds
    assert "GradeResult" in getattr(reg.termination, "name", repr(reg.termination))
```

New:

```python
    kinds = {producer.kind for producer in topo.producers}
    assert "grader" in kinds, (
        "container_solve_and_grade_arm must build a topology declaring the grader kind — "
        "otherwise it cannot join SWEBENCH_ARMS=solve_and_grade mode."
    )
    assert "solve" in kinds
    assert "GradeResult" in topo.termination_policy.name
```

### Content assertions

- `sh -c '! grep -n "to_registration" research/tests/swebench/test_assay_swebench_matrix.py research/tests/swebench/test_container_solve_and_grade_arm.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check research/tests/swebench/test_assay_swebench_matrix.py research/tests/swebench/test_container_solve_and_grade_arm.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check research/tests/swebench/test_assay_swebench_matrix.py research/tests/swebench/test_container_solve_and_grade_arm.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest research/tests/swebench/test_assay_swebench_matrix.py research/tests/swebench/test_container_solve_and_grade_arm.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 16: an event type and a firing policy are compared as the types they are, not by their names.
- 21: the tests read the Topology an arm gives its caller.

## done criteria

Both files pass and call no `to_registration()`.

## notes

A TerminationPolicy always has a `name`, so the `getattr` with a second choice goes.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
