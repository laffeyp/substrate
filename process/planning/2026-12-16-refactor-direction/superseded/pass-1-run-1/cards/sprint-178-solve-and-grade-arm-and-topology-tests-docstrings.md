# Sprint 178 — the solve-and-grade arm and topology tests open with one plain sentence

```yaml
---
id: 178
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `76feb96b`. No card before this one changes either file.

## scope

Replace the module docstrings of `research/tests/swebench/test_solve_and_grade_arm_and_suite.py` (which cites sprint 197) and `research/tests/swebench/test_solve_and_grade_topology.py` (which cites sprint 196) with one plain sentence each, saying what the file tests. The property to check: each file's module docstring is one line, equal to the sentence below, and both files pass their eight tests.

## prerequisites

- none (deck order: after 177)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `research/tests/swebench/test_solve_and_grade_arm_and_suite.py` (122 lines)
- `research/tests/swebench/test_solve_and_grade_topology.py` (122 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Lines 1–2, the license header, are not changed in either file. Neither file has a NOTE comment.
- Only the docstring lines below change. No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `research/tests/swebench/test_solve_and_grade_arm_and_suite.py`
- `research/tests/swebench/test_solve_and_grade_topology.py`

### Steps

1. In `research/tests/swebench/test_solve_and_grade_arm_and_suite.py`, replace lines 3–13.

   Old:

```python
"""Sprint 197 (roadmap v2 S6 consumer): arm + suite builders for the solve-and-grade topology.

`swebench_solve_and_grade_arm` returns an Arm whose `build(case)` produces a topology that
emits `GradeResult` on the cell's record. `swebench_solve_and_grade_suite` returns a Suite
whose oracle is `SwebenchLogProjectionOracle` — reads `GradeResult` off each cell's record
instead of running the harness externally.

Substance tests without live Docker: build a Case with a fixture payload, build an arm,
verify `arm.build(case)` returns a callable topology; verify the suite's oracle is the
projection variant; verify the arm registers the grader producer.
"""
```

   New:

```python
"""Tests the solve-and-grade arm and suite builders."""
```

   The file is then 112 lines; the blank line and `from __future__ import annotations` follow unchanged.

2. In `research/tests/swebench/test_solve_and_grade_topology.py`, replace lines 3–17.

   Old:

```python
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

```python
"""Tests the solve-and-grade topology and the log-projection oracle that reads its GradeResult."""
```

   The file is then 108 lines; the blank line and `from __future__ import annotations` follow unchanged.

### Content assertions

- `sed -n 3p research/tests/swebench/test_solve_and_grade_arm_and_suite.py` prints `"""Tests the solve-and-grade arm and suite builders."""`.
- `sed -n 3p research/tests/swebench/test_solve_and_grade_topology.py` prints `"""Tests the solve-and-grade topology and the log-projection oracle that reads its GradeResult."""`.
- `test "$(wc -l < research/tests/swebench/test_solve_and_grade_arm_and_suite.py)" -eq 112 && test "$(wc -l < research/tests/swebench/test_solve_and_grade_topology.py)" -eq 108` returns 0.
- `sh -c "! grep -qiE 'sprint' research/tests/swebench/test_solve_and_grade_arm_and_suite.py research/tests/swebench/test_solve_and_grade_topology.py"` returns 0.
- `head -1 research/tests/swebench/test_solve_and_grade_arm_and_suite.py research/tests/swebench/test_solve_and_grade_topology.py | grep -c SPDX` prints `2`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/tests/swebench/test_solve_and_grade_arm_and_suite.py research/tests/swebench/test_solve_and_grade_topology.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/tests/swebench/test_solve_and_grade_arm_and_suite.py research/tests/swebench/test_solve_and_grade_topology.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest research/tests/swebench/test_solve_and_grade_arm_and_suite.py research/tests/swebench/test_solve_and_grade_topology.py -q -m "not realmodel and not swebench_harness"`

No `mypy` command: both files are under `research/tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- The pytest command reports `8 passed` (4 and 4), as at `76feb96b`. No Docker, network or model is used; the fixture repositories are git repositories in temporary folders.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both files open, after the license header, with one plain sentence saying what they test, and every command above returns 0.

## notes

- Gap B of the review, entries 49 and 50 of the list in `DECK-chunk-1.md` (deck Settled 9).
- The second sentence is 98 columns with its quotes, within `W505` (100).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
