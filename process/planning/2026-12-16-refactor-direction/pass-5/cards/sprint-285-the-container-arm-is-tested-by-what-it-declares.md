---
id: 285
status: pending
phase: 5
pass_kind: functional
---

# Sprint 285 — the container arm is tested by what it declares

## scope

The two tests of the container arm with a grade build their topology once and read it as `BackendWithGrade`. The one that needs Docker runs the topology by its own `run` and reads its events by type.

## prerequisites

- 161 (writes `example_topologies/recorded_events.py`)
- 278 (writes `BackendWithGrade`, and renames it in both files)

## context_files

- `../standards/python-form.md`, rules 12 and 21
- `../sdd-kit-3/AGENTS.md`
- `research/swebench/matrix.py`, as card 278 leaves it
- `research/tests/swebench/test_container_solve_and_grade_arm.py`
- `research/tests/swebench/test_container_solve_and_grade_arm_e2e.py`

## signal contract

### Emits

- none — tests only

### Consumes

- the files under `context_files`

### Invariants

- Every assertion of the five tests stays.
- The test that needs Docker keeps its marker, its limit of 300 seconds and its two reasons to be skipped.

## artifact contract

### Files created

- none

### Files modified

- `research/tests/swebench/test_container_solve_and_grade_arm.py`
- `research/tests/swebench/test_container_solve_and_grade_arm_e2e.py`

### Edits

1. **`research/tests/swebench/test_container_solve_and_grade_arm.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the shape of the container solve-and-grade topology and its arm."""

from __future__ import annotations

import pytest

from research.assay.suite import Case
from research.swebench.matrix import BackendWithGrade, container_solve_and_grade_arm
from research.swebench.solver.records import GradeResult, SelectedPatch
from substrate import Once


@pytest.fixture
def backend(tmp_path) -> BackendWithGrade:
    return BackendWithGrade(
        lambda: "diff --git a/x b/x\n--- a/x\n+++ b/x\n@@ -1 +1 @@\n-a\n+b\n",
        instance_id="pallets__flask-4045",
        dataset_name="princeton-nlp/SWE-bench_Lite",
        model_name="substrate",
        run_id="test-run",
        report_dir=tmp_path,
        grade_timeout_seconds=60,
    )


def test_the_backend_declares_a_solver_and_a_grader(backend):
    assert {producer.kind: producer.emits for producer in backend.producers} == {
        "solve": (SelectedPatch,),
        "grader": (GradeResult,),
    }


def test_the_grader_starts_once_on_a_selected_patch(backend):
    (grade,) = backend.triggers

    assert grade.start.kind == "grader"
    assert "SelectedPatch" in grade.kinds
    assert isinstance(grade.policy, Once)


def test_the_backend_ends_on_a_grade_or_when_nothing_is_left(backend):
    end = backend.termination_policy.name

    assert "GradeResult" in end
    assert "quiescence" in end


def test_the_arm_builds_a_backend_with_a_grade(tmp_path):
    arm = container_solve_and_grade_arm(
        "tool_loop_container",
        "ablation",
        model="qwen2.5-coder:7b",
        report_root=tmp_path,
        dataset_name="princeton-nlp/SWE-bench_Lite",
        max_steps=8,
    )
    case = Case(
        case_id="pallets_1776_flask-4045",
        payload={},
        ground_truth={"instance_id": "pallets__flask-4045"},
    )

    topology = arm.build(case)

    assert isinstance(topology, BackendWithGrade)
    assert {producer.kind for producer in topology.producers} == {"solve", "grader"}
    assert "GradeResult" in topology.termination_policy.name
```

2. **`research/tests/swebench/test_container_solve_and_grade_arm_e2e.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the container solve-and-grade topology end to end against Docker and the harness."""

from __future__ import annotations

import subprocess

import pytest

from example_topologies.recorded_events import recorded
from research.swebench.matrix import BackendWithGrade
from research.swebench.solver.records import GradeResult, SelectedPatch

_IMAGE = "swebench/sweb.eval.x86_64.pallets_1776_flask-4045:latest"
_PATCH = "diff --git a/x b/x\n"


def _docker_answer(*arguments: str) -> str:
    try:
        answer = subprocess.run(
            ["docker", *arguments], capture_output=True, text=True, timeout=15, check=True
        )
    except (subprocess.SubprocessError, FileNotFoundError):
        return ""
    return answer.stdout.strip()


@pytest.mark.swebench_harness
@pytest.mark.timeout(300)
async def test_a_backend_with_a_grade_fires_end_to_end(tmp_path):
    if not _docker_answer("version", "--format", "{{.Client.Version}}"):
        pytest.skip("Docker daemon did not answer `docker version` within 15 s")
    if not _docker_answer("images", "-q", _IMAGE):
        pytest.skip("swebench flask-4045 eval image not cached, or `docker images` timed out")
    backend = BackendWithGrade(
        lambda: _PATCH,
        instance_id="pallets__flask-4045",
        dataset_name="princeton-nlp/SWE-bench_Lite",
        model_name="substrate-test",
        run_id="s199d-e2e",
        report_dir=tmp_path / "reports",
        grade_timeout_seconds=180,
    )

    result = await backend.run(tmp_path / "run")

    assert result.status == "finalised"
    (selected,) = recorded(tmp_path / "run", SelectedPatch)
    assert selected.model_patch == _PATCH
    (grade,) = recorded(tmp_path / "run", GradeResult)
    assert grade.instance_id == "pallets__flask-4045"
    assert grade.verdict in ("fail", "no_verdict")
```

### Content assertions

- `sh -c '! git grep -nE "substrate\.(runtime|topology\.definition)" -- research/tests/swebench'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check research/tests/swebench` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check research/tests/swebench` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 research/tests/swebench/test_container_solve_and_grade_arm.py research/tests/swebench/test_container_solve_and_grade_arm_e2e.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest research/tests/swebench/test_container_solve_and_grade_arm.py research/tests/swebench/test_container_solve_and_grade_arm_e2e.py` returns 0

Named for the close, because it needs Docker, the extra `swebench` and the image of flask-4045: `SWEBENCH_HARNESS_ENABLE=1 uv run --locked --extra dev --extra swebench --python 3.12 pytest research/tests/swebench/test_container_solve_and_grade_arm_e2e.py`.

## observation contract

None here. The test named for the close runs the topology against Docker.

## rules

- 12: `recorded` reads the events, and one function asks `docker`, where two did.
- 21: three tests built the same topology with the same seven arguments; a fixture builds it.

## done criteria

No test of `research/tests/swebench/` uses an old path of the core.

## notes

The content assertion holds after this card because cards 271 to 279 rewrote the other files that named those paths.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two tests of one topology, one concept.
