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
