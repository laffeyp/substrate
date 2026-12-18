---
id: 429
status: pending
phase: 1
pass_kind: docs
---

# Sprint 429 — finish the container solve-and-grade tests

## scope

Finish `research/tests/swebench/test_container_solve_and_grade_arm.py` and `research/tests/swebench/test_container_solve_and_grade_arm_e2e.py`: the docstring of each becomes one plain sentence that says what the module tests. No other line changes.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `research/tests/swebench/test_container_solve_and_grade_arm.py`
- `research/tests/swebench/test_container_solve_and_grade_arm_e2e.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No test, import, mark or assertion changes.
- Both files stay in their folder.

## artifact contract

### Files created

- none

### Files modified

- `research/tests/swebench/test_container_solve_and_grade_arm.py`
- `research/tests/swebench/test_container_solve_and_grade_arm_e2e.py`

### Edits

**`research/tests/swebench/test_container_solve_and_grade_arm.py`**, lines 3–19. Old:

```
"""Sprint 199d (roadmap v2 S7b follow-on): `container_solve_and_grade_arm` +
`_backend_topology_with_grade`.

Container_arm's pre-Sprint-199d topology emitted only `SelectedPatch` — no in-topology
grade — so a matrix run that included the container arm had to use `SwebenchRecordOracle`
(external harness call from the oracle). Sprint 199d adds a grade producer that fires on
`SelectedPatch` and emits `GradeResult`; the arm can now join `SWEBENCH_ARMS=solve_and_grade`
mode under `swebench_log_projection_oracle` — the log-projection path Sprint 197 landed.

Tests pin the extracted contract:
- `_backend_topology_with_grade` declares BOTH `solve` (SelectedPatch) and `grader` (GradeResult)
  producer kinds.
- The trigger fires the grader on SelectedPatch.
- Termination waits for GradeResult, not just SelectedPatch (so the grader completes before
  the run finalises).
- `container_solve_and_grade_arm` returns an Arm whose `build(case)` reproduces the shape.
"""
```

New:

```
"""Tests the shape of the container solve-and-grade topology and its arm."""
```

**`research/tests/swebench/test_container_solve_and_grade_arm_e2e.py`**, lines 3–17. Old:

```
"""Sprint 199d observation contract: end-to-end fire of `_backend_topology_with_grade`
against a real Runtime + real Docker grader.

The four shape tests in `test_container_solve_and_grade_arm.py` prove the topology
declares `solve` + `grader` producer kinds, the trigger fires on `SelectedPatch`, and
the termination waits for `GradeResult`. This test proves BEHAVIOR: a stub solve emits
`SelectedPatch`, the grader fires against a real SWE-bench eval image + harness, and
`GradeResult` lands on the record. Uses `pallets__flask-4045` (Lite instance whose eval
image is cached on this box) with an EMPTY patch that the harness will grade as fail
without any real work — the point is the wire, not a solve.

In the opt-in Docker tier (`swebench_harness`; conftest.py skips it unless
SWEBENCH_HARNESS_ENABLE=1). When enabled, it skips if the Docker daemon does not answer or the
flask-4045 eval image is missing; the probes run inside the test, not at import.
"""
```

New:

```
"""Tests the container solve-and-grade topology end to end against Docker and the harness."""
```

### Content assertions

- `grep -qxF '"""Tests the shape of the container solve-and-grade topology and its arm."""' research/tests/swebench/test_container_solve_and_grade_arm.py`
- `grep -qxF '"""Tests the container solve-and-grade topology end to end against Docker and the harness."""' research/tests/swebench/test_container_solve_and_grade_arm_e2e.py`
- `python3 -c "import ast,sys; d=[ast.get_docstring(ast.parse(open(p).read())) for p in sys.argv[1:]]; sys.exit(any(x is None or chr(10) in x for x in d))" research/tests/swebench/test_container_solve_and_grade_arm.py research/tests/swebench/test_container_solve_and_grade_arm_e2e.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check research/tests/swebench/test_container_solve_and_grade_arm.py research/tests/swebench/test_container_solve_and_grade_arm_e2e.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check research/tests/swebench/test_container_solve_and_grade_arm.py research/tests/swebench/test_container_solve_and_grade_arm_e2e.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml research/tests/swebench/test_container_solve_and_grade_arm.py research/tests/swebench/test_container_solve_and_grade_arm_e2e.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest research/tests/swebench/test_container_solve_and_grade_arm.py research/tests/swebench/test_container_solve_and_grade_arm_e2e.py` returns 0

## observation contract

None; the card changes no behavior.

## done criteria

Each module opens with its one sentence, and the checks above exit 0.

## notes

The end-to-end test is skipped unless `SWEBENCH_HARNESS_ENABLE=1`, as it is today.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
