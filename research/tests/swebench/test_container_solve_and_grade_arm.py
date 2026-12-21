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
