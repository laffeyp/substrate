# Sprint 174 — the container solve-and-grade tests open with one plain sentence

```yaml
---
id: 174
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `76feb96b`. No card before this one changes either file.

## scope

Replace the module docstrings of `research/tests/swebench/test_container_solve_and_grade_arm.py` and `research/tests/swebench/test_container_solve_and_grade_arm_e2e.py` (each of which cites sprint 199d, the first also 197) with one plain sentence each, saying what the file tests. The property to check: each file's module docstring is one line, equal to the sentence below, and the two files pass and deselect as before.

## prerequisites

- none (deck order: after 173)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `research/tests/swebench/test_container_solve_and_grade_arm.py` (112 lines)
- `research/tests/swebench/test_container_solve_and_grade_arm_e2e.py` (92 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Lines 1–2, the license header, are not changed in either file. Neither file has a NOTE comment.
- Only the docstring lines below change; the `swebench_harness` and `timeout(300)` marks stay. No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `research/tests/swebench/test_container_solve_and_grade_arm.py`
- `research/tests/swebench/test_container_solve_and_grade_arm_e2e.py`

### Steps

1. In `research/tests/swebench/test_container_solve_and_grade_arm.py`, replace lines 3–19.

   Old:

```python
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

```python
"""Tests the shape of the container solve-and-grade topology and its arm."""
```

   The file is then 96 lines; the blank line and `from __future__ import annotations` follow unchanged.

2. In `research/tests/swebench/test_container_solve_and_grade_arm_e2e.py`, replace lines 3–17.

   Old:

```python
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

```python
"""Tests the container solve-and-grade topology end to end against Docker and the harness."""
```

   The file is then 78 lines; the blank line and `from __future__ import annotations` follow unchanged.

### Content assertions

- `sed -n 3p research/tests/swebench/test_container_solve_and_grade_arm.py` prints `"""Tests the shape of the container solve-and-grade topology and its arm."""`.
- `sed -n 3p research/tests/swebench/test_container_solve_and_grade_arm_e2e.py` prints `"""Tests the container solve-and-grade topology end to end against Docker and the harness."""`.
- `test "$(wc -l < research/tests/swebench/test_container_solve_and_grade_arm.py)" -eq 96 && test "$(wc -l < research/tests/swebench/test_container_solve_and_grade_arm_e2e.py)" -eq 78` returns 0.
- `sh -c "! grep -qiE 'sprint' research/tests/swebench/test_container_solve_and_grade_arm.py research/tests/swebench/test_container_solve_and_grade_arm_e2e.py"` returns 0.
- `head -1 research/tests/swebench/test_container_solve_and_grade_arm.py research/tests/swebench/test_container_solve_and_grade_arm_e2e.py | grep -c SPDX` prints `2`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/tests/swebench/test_container_solve_and_grade_arm.py research/tests/swebench/test_container_solve_and_grade_arm_e2e.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/tests/swebench/test_container_solve_and_grade_arm.py research/tests/swebench/test_container_solve_and_grade_arm_e2e.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest research/tests/swebench/test_container_solve_and_grade_arm.py research/tests/swebench/test_container_solve_and_grade_arm_e2e.py -q -m "not realmodel and not swebench_harness"`

No `mypy` command: both files are under `research/tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- The pytest command reports `4 passed, 1 deselected` at `76feb96b`; the deselected test is the end-to-end one, marked `swebench_harness`. The card leaves these counts as they are.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both files open, after the license header, with one plain sentence saying what they test, and every command above returns 0.

## notes

- Gap B of the review, entries 41 and 42 of the list in `DECK-chunk-1.md` (deck Settled 9).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
