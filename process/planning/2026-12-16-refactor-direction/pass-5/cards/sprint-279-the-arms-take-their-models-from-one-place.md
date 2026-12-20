---
id: 279
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 279 — the arms take their models from one place

## scope

The two arms of `arms.py` take their models from `ollama_responders` and the repair from `repair_from_payload`, and import what they use at the top. The tests of the arms import at their top and share one prepared case.

## prerequisites

- 262 (writes the fixture `git_repository`)
- 277 (writes `SwebenchSolveAndGrade`)
- 278 (writes `ollama_responders` and `repair_from_payload`)

## context_files

- `../standards/python-form.md`, rules 9, 12 and 21
- `../sdd-kit-3/AGENTS.md`
- `research/swebench/arms.py`, as card 277 leaves it
- `research/swebench/matrix.py`, `research/swebench/solve_and_grade.py`, `research/swebench/suite.py`
- `research/tests/swebench/test_assay_swebench_suite.py`, `test_solve_and_grade_arm_and_suite.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `solver_topology_from_payload`, `swebench_solver_arm` and `swebench_solve_and_grade_arm` keep their parameters and defaults. `repro_k` is taken and changes nothing, as today.
- An arm without `n` drafts once with each of its models.

## artifact contract

### Files created

- none

### Files modified

- `research/swebench/arms.py`
- `research/tests/swebench/test_assay_swebench_suite.py`
- `research/tests/swebench/test_solve_and_grade_arm_and_suite.py`

### Edits

1. **`research/swebench/arms.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""SWE-bench Arms over a prepared Case payload.

THE ARM CONTRACT: a topology is a valid SWE-bench Arm iff `build(case)` returns a topology that
emits a `SelectedPatch` carrying its model_patch (what `model_patch_from_record` reads). The
pipeline arm built here (`swebench_solver_arm`) does; other topologies (a tool agent, an ensemble)
provide their own arm builder over the same payload.
"""

from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path
from typing import cast

from research.assay.suite import Arm, Case, Topology
from research.swebench.matrix import ollama_responders, repair_from_payload
from research.swebench.solve_and_grade import SwebenchSolveAndGrade
from research.swebench.suite import PreparedPayload, safe_case_id
from research.swebench.utils import instance_id_of
from substrate_language_models.model_call import Responder
from substrate_language_models.rate_limit import SemaphorePool


def solver_topology_from_payload(
    payload: PreparedPayload,
    responders: Sequence[Responder],
    *,
    n: int,
    max_rounds: int,
    repro_k: int = 1,
) -> Topology:
    return repair_from_payload(payload, responders, n=n, max_rounds=max_rounds)


def swebench_solver_arm(
    name: str,
    role: str,
    *,
    models: Sequence[str],
    n: int | None = None,
    max_rounds: int = 2,
    max_tokens: int = 2048,
    gates: SemaphorePool | None = None,
) -> Arm:
    slots = len(models) if n is None else n
    pool = SemaphorePool() if gates is None else gates

    def build(case: Case) -> Topology:
        payload = cast(PreparedPayload, case.payload)
        responders = ollama_responders(models, slots, max_tokens=max_tokens, gates=pool)
        return solver_topology_from_payload(payload, responders, n=slots, max_rounds=max_rounds)

    return Arm(name=name, role=role, build=build)


def swebench_solve_and_grade_arm(
    name: str,
    role: str,
    *,
    models: Sequence[str],
    report_root: Path | str,
    dataset_name: str,
    model_name: str = "substrate",
    grade_timeout_seconds: int = 1800,
    n: int | None = None,
    max_rounds: int = 2,
    max_tokens: int = 2048,
    split: str = "test",
    namespace: str = "swebench",
    gates: SemaphorePool | None = None,
) -> Arm:
    slots = len(models) if n is None else n
    pool = SemaphorePool() if gates is None else gates

    def build(case: Case) -> Topology:
        payload = cast(PreparedPayload, case.payload)
        instance_id = instance_id_of(case.ground_truth)
        return SwebenchSolveAndGrade(
            responders=ollama_responders(models, slots, max_tokens=max_tokens, gates=pool),
            base_checkout=payload["base_checkout"],
            issue=payload["issue"],
            repo_skeleton=payload["repo_skeleton"],
            known_files=set(payload["known_files"]),
            instance_id=instance_id,
            dataset_name=dataset_name,
            model_name=model_name,
            run_id=f"{name}-{safe_case_id(instance_id)}",
            report_dir=report_root,
            grade_timeout_seconds=grade_timeout_seconds,
            split=split,
            namespace=namespace,
            n=slots,
            max_rounds=max_rounds,
        )

    return Arm(name=name, role=role, build=build)


__all__ = [
    "solver_topology_from_payload",
    "swebench_solver_arm",
    "swebench_solve_and_grade_arm",
]
```

2. **`research/tests/swebench/test_assay_swebench_suite.py`**. Its imports. Old, as card 014 leaves them:

```python
from substrate.topology.definition import Topology
from research.assay.suite import BASELINE, FULL, Case
from research.swebench.arms import solver_topology_from_payload, swebench_solver_arm
from research.swebench.suite import safe_case_id, swebench_suite
```

New:

```python
from research.assay.suite import BASELINE, FULL, Case
from research.swebench.arms import solver_topology_from_payload, swebench_solver_arm
from research.swebench.solver.assemble import SwebenchRepair
from research.swebench.suite import safe_case_id, swebench_suite
from substrate_language_models.deterministic_responder import DeterministicResponder
```

Old, with the two assertions below it:

```python
def test_solver_topology_from_payload_returns_a_topology():
    from substrate_language_models.deterministic_responder import DeterministicResponder

    topo = solver_topology_from_payload(
        _PAYLOAD, [DeterministicResponder(), DeterministicResponder()], n=2, max_rounds=1
    )
    assert isinstance(topo, Topology)


def test_solver_arm_build_returns_a_topology_from_a_case():
    arm = swebench_solver_arm("full", FULL, models=["qwen2.5-coder:7b"], n=2)
    assert arm.role == FULL
    assert isinstance(arm.build(_case()), Topology)
```

New:

```python
def test_a_payload_becomes_a_repair():
    repair = solver_topology_from_payload(
        _PAYLOAD, [DeterministicResponder(), DeterministicResponder()], n=2, max_rounds=1
    )

    assert isinstance(repair, SwebenchRepair)


def test_the_solver_arm_builds_a_repair_from_a_case():
    arm = swebench_solver_arm("full", FULL, models=["qwen2.5-coder:7b"], n=2)

    assert arm.role == FULL
    assert isinstance(arm.build(_case()), SwebenchRepair)
```

3. **`research/tests/swebench/test_solve_and_grade_arm_and_suite.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the solve-and-grade arm and suite builders."""

from __future__ import annotations

import pytest

from research.assay.suite import FULL, Arm, Case
from research.swebench import arms, suite
from research.swebench.arms import swebench_solve_and_grade_arm
from research.swebench.oracles import SwebenchLogProjectionOracle
from research.swebench.solve_and_grade import SwebenchSolveAndGrade
from research.swebench.solver.records import GradeResult
from research.swebench.suite import swebench_solve_and_grade_suite


@pytest.fixture
def case(git_repository) -> Case:
    return Case(
        case_id="test_1776_instance",
        payload={
            "base_checkout": str(git_repository({"m.py": b"def f(x):\n    return x\n"})),
            "repo_skeleton": "m.py\n",
            "known_files": ["m.py"],
            "regression_files": [],
            "exclude": [],
            "spec": {},
            "passed_at_base": [],
            "image": "swebench.eval.test.instance.hash",
            "issue": "off by one",
        },
        ground_truth={"instance_id": "test__instance", "patch": ""},
    )


@pytest.fixture
def arm(tmp_path) -> Arm:
    return swebench_solve_and_grade_arm(
        name="solve_grade_test",
        role=FULL,
        models=["deterministic:test"],
        report_root=tmp_path / "reports",
        dataset_name="princeton-nlp/SWE-bench_Lite",
        grade_timeout_seconds=60,
        n=1,
        max_rounds=1,
    )


def test_the_arm_builds_a_topology_with_a_grader(arm, case):
    topology = arm.build(case)

    assert isinstance(topology, SwebenchSolveAndGrade)
    emitted = {producer.kind: producer.emits for producer in topology.producers}
    assert emitted["grader"] == (GradeResult,)


def test_solve_and_grade_suite_uses_log_projection_oracle(arm, case):
    graded = swebench_solve_and_grade_suite(
        cases=[case], arms=[arm], control_arm="solve_grade_test"
    )

    assert isinstance(graded.oracle, SwebenchLogProjectionOracle)


def test_solve_and_grade_arm_and_suite_exported():
    assert "swebench_solve_and_grade_arm" in arms.__all__
    assert "swebench_solve_and_grade_suite" in suite.__all__
```

### Content assertions

- `sh -c '! grep -nE "^ +(from|import) " research/swebench/arms.py research/tests/swebench/test_assay_swebench_suite.py research/tests/swebench/test_solve_and_grade_arm_and_suite.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check research/swebench research/tests/swebench` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check research/swebench research/tests/swebench` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 research/swebench/arms.py research/tests/swebench/test_assay_swebench_suite.py research/tests/swebench/test_solve_and_grade_arm_and_suite.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest research/tests/swebench` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 9: `matrix.py` imports nothing of `arms.py`, so nothing here needs to wait for a call.
- 12: both arms listed their models as `matrix.py` does.
- 21: two tests that built one arm and asked two things of it are one.

## done criteria

Each arm is built from the parts of `matrix.py`.

## notes

The docstring states the contract of an Arm and stays. The topology with a grade takes eight settings of its own beside the payload, so its call stays written out.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One module and its two tests, one concept.
