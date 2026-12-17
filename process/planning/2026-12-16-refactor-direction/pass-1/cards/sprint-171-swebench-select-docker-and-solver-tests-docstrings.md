# Sprint 171 — the Docker runner and solver tests open with one plain sentence

```yaml
---
id: 171
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `76feb96b`. No card before this one changes either file.

## scope

Replace the module docstrings of `research/tests/swebench/solver/test_swebench_select_docker.py` (which names `scripts/docker_runner_smoke.py`, a path that does not exist) and `research/tests/swebench/solver/test_swebench_solver.py` (which cites sprint 451) with one plain sentence each, saying what the file tests. The property to check: each file's module docstring is one line, equal to the sentence below, and both files pass their fourteen tests.

## prerequisites

- none (deck order: after 170)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `research/tests/swebench/solver/test_swebench_select_docker.py` (85 lines)
- `research/tests/swebench/solver/test_swebench_solver.py` (181 lines)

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

- `research/tests/swebench/solver/test_swebench_select_docker.py`
- `research/tests/swebench/solver/test_swebench_solver.py`

### Steps

1. In `research/tests/swebench/solver/test_swebench_select_docker.py`, replace lines 3–5.

   Old:

```python
"""Unit tests for the non-Docker parts of select_docker (the image name + the firewall-keeping
regression command). The real DockerTestRunner.run is verified by scripts/docker_runner_smoke.py
against a live image."""
```

   New:

```python
"""Tests the Docker test runner's image names and regression commands, without Docker."""
```

   The file is then 83 lines; the blank line and `from research.swebench.solver.docker_test_runner import (` follow unchanged.

2. In `research/tests/swebench/solver/test_swebench_solver.py`, replace lines 3–8.

   Old:

```python
"""End-to-end observation contract for `swebench_repair_topology` (LOCALIZE -> best-of-N REPAIR ->
emit the first applied patch) on a FIXTURE repo with deterministic responders. The record is the
observable: a SelectedPatch with the resolving diff and a RepairSummary come out the far end, and a
model failure in either model-calling phase records ProducerFailed with no SelectedPatch (the
2026-08-09 halt-on-error contract). Sprint 451 removed the retired test-selection topology and the
tests that drove only it."""
```

   New:

```python
"""Tests the SWE-bench repair topology end to end on a fixture repository."""
```

   The file is then 176 lines; the blank line and `import subprocess` follow unchanged.

### Content assertions

- `sed -n 3p research/tests/swebench/solver/test_swebench_select_docker.py` prints `"""Tests the Docker test runner's image names and regression commands, without Docker."""`.
- `sed -n 3p research/tests/swebench/solver/test_swebench_solver.py` prints `"""Tests the SWE-bench repair topology end to end on a fixture repository."""`.
- `test "$(wc -l < research/tests/swebench/solver/test_swebench_select_docker.py)" -eq 83 && test "$(wc -l < research/tests/swebench/solver/test_swebench_solver.py)" -eq 176` returns 0.
- `sh -c "! grep -qiE 'sprint|docker_runner_smoke' research/tests/swebench/solver/test_swebench_select_docker.py research/tests/swebench/solver/test_swebench_solver.py"` returns 0.
- `head -1 research/tests/swebench/solver/test_swebench_select_docker.py research/tests/swebench/solver/test_swebench_solver.py | grep -c SPDX` prints `2`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/tests/swebench/solver/test_swebench_select_docker.py research/tests/swebench/solver/test_swebench_solver.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/tests/swebench/solver/test_swebench_select_docker.py research/tests/swebench/solver/test_swebench_solver.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest research/tests/swebench/solver/test_swebench_select_docker.py research/tests/swebench/solver/test_swebench_solver.py -q -m "not realmodel and not swebench_harness"`

No `mypy` command: both files are under `research/tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- The pytest command reports `14 passed` (9 and 5), as at `76feb96b`. No Docker, network or model is used.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both files open, after the license header, with one plain sentence saying what they test, and every command above returns 0.

## notes

- Gap B of the review, entries 35 and 36 of the list in `DECK-chunk-1.md` (deck Settled 9).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
