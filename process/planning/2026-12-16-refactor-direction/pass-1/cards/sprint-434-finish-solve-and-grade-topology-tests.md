---
id: 434
status: pending
phase: 1
pass_kind: docs
---

# Sprint 434 — finish the solve-and-grade topology tests

## scope

Finish `research/tests/swebench/test_solve_and_grade_topology.py`: its docstring becomes one plain sentence that says what the module tests. No other line changes.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `research/tests/swebench/test_solve_and_grade_topology.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No test, import or assertion changes.
- The file stays in its folder.

## artifact contract

### Files created

- none

### Files modified

- `research/tests/swebench/test_solve_and_grade_topology.py`

### Edits

**`research/tests/swebench/test_solve_and_grade_topology.py`**, lines 3–17. Old:

```
"""Sprint 196 (roadmap v2 S6 part 2 of 2): `swebench_solve_and_grade_topology` runs the
repair loop + grade producer end-to-end; `SwebenchLogProjectionOracle` projects
`GradeResult` off the record.

The end-to-end path (fixture repo + deterministic responders + real `run_swebench_one`)
would require Docker + the swebench harness install. The tests here cover:

- The topology builds without error and registers the grader producer with the correct
  schemas.
- `SwebenchLogProjectionOracle.grade` reads a `GradeResult` off a synthetic record and
  returns a `Result` whose verdict + reason + replayable match.
- The oracle's fallback (no `GradeResult` on the record) returns `Verdict.FAIL` with the
  expected detail — the honest "arm produced no patch to grade" state that Exhausted or
  no-SelectedPatch paths produce.
"""
```

New:

```
"""Tests the solve-and-grade topology and the log-projection oracle that reads its GradeResult."""
```

### Content assertions

- `grep -qxF '"""Tests the solve-and-grade topology and the log-projection oracle that reads its GradeResult."""' research/tests/swebench/test_solve_and_grade_topology.py`
- `python3 -c "import ast,sys; d=[ast.get_docstring(ast.parse(open(p).read())) for p in sys.argv[1:]]; sys.exit(any(x is None or chr(10) in x for x in d))" research/tests/swebench/test_solve_and_grade_topology.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check research/tests/swebench/test_solve_and_grade_topology.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check research/tests/swebench/test_solve_and_grade_topology.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml research/tests/swebench/test_solve_and_grade_topology.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest research/tests/swebench/test_solve_and_grade_topology.py` returns 0

## observation contract

None; the card changes no behavior.

## done criteria

The module opens with its one sentence, and the checks above exit 0.

## notes

None.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
