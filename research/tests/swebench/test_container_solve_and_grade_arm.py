# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the shape of the container solve-and-grade topology and its arm."""

from __future__ import annotations

from pathlib import Path
from research.assay.suite import Case
from research.swebench.matrix import (
    _backend_topology_with_grade,
    container_solve_and_grade_arm,
)
from research.swebench.solver.records import GradeResult, SelectedPatch
from substrate import Once


def _dummy_solve() -> str:
    return "diff --git a/x b/x\n--- a/x\n+++ b/x\n@@ -1 +1 @@\n-a\n+b\n"


def test_backend_topology_with_grade_declares_solve_and_grader():
    topo = _backend_topology_with_grade(
        _dummy_solve,
        instance_id="pallets__flask-4045",
        dataset_name="princeton-nlp/SWE-bench_Lite",
        model_name="substrate",
        run_id="test-run",
        report_dir=Path("/tmp/does-not-matter"),
        grade_timeout_seconds=60,
    )
    emitted = {producer.kind: producer.emits for producer in topo.producers}
    assert "solve" in emitted, "solve producer missing"
    assert "grader" in emitted, "grader producer missing"
    assert emitted["solve"] == (SelectedPatch,)
    assert emitted["grader"] == (GradeResult,)


def test_backend_topology_with_grade_triggers_grader_on_selected_patch():
    topo = _backend_topology_with_grade(
        _dummy_solve,
        instance_id="pallets__flask-4045",
        dataset_name="princeton-nlp/SWE-bench_Lite",
        model_name="substrate",
        run_id="test-run",
        report_dir=Path("/tmp/does-not-matter"),
        grade_timeout_seconds=60,
    )
    grade_triggers = [t for t in topo.triggers if t.start.kind == "grader"]
    assert len(grade_triggers) == 1, f"expected one grade trigger; got {topo.triggers}"
    assert "SelectedPatch" in grade_triggers[0].kinds
    assert isinstance(grade_triggers[0].policy, Once)


def test_backend_topology_with_grade_terminates_on_grade_result():
    topo = _backend_topology_with_grade(
        _dummy_solve,
        instance_id="pallets__flask-4045",
        dataset_name="princeton-nlp/SWE-bench_Lite",
        model_name="substrate",
        run_id="test-run",
        report_dir=Path("/tmp/does-not-matter"),
        grade_timeout_seconds=60,
    )
    termination_str = topo.termination_policy.name
    assert "GradeResult" in termination_str, (
        f"termination policy must wait for GradeResult, not just SelectedPatch; "
        f"got: {termination_str}"
    )
    assert "quiescence" in termination_str, (
        f"termination must include quiescence fallback for the no-patch path; "
        f"got: {termination_str}"
    )


def test_container_solve_and_grade_arm_build_returns_topology_with_grader():
    arm = container_solve_and_grade_arm(
        "tool_loop_container",
        "ablation",
        model="qwen2.5-coder:7b",
        report_root=Path("/tmp/does-not-matter"),
        dataset_name="princeton-nlp/SWE-bench_Lite",
        max_steps=8,
    )
    case = Case(
        case_id="pallets_1776_flask-4045",
        payload={},
        ground_truth={"instance_id": "pallets__flask-4045"},
    )
    topo = arm.build(case)
    kinds = {producer.kind for producer in topo.producers}
    assert "grader" in kinds, (
        "container_solve_and_grade_arm must build a topology declaring the grader kind — "
        "otherwise it cannot join SWEBENCH_ARMS=solve_and_grade mode."
    )
    assert "solve" in kinds
    assert "GradeResult" in topo.termination_policy.name
