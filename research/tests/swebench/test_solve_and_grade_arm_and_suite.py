# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the solve-and-grade arm and suite builders."""

from __future__ import annotations

import subprocess
import tempfile
from pathlib import Path

from substrate.topology.definition import Topology


def _fixture_repo() -> str:
    d = tempfile.mkdtemp()
    (Path(d) / "m.py").write_text("def f(x):\n    return x\n")
    subprocess.run(["git", "init", "-q"], cwd=d, check=True)
    subprocess.run(["git", "add", "."], cwd=d, check=True)
    subprocess.run(
        ["git", "-c", "user.email=a@b", "-c", "user.name=a", "commit", "-q", "-m", "init"],
        cwd=d,
        check=True,
    )
    return d


def _fixture_case():
    from research.assay.suite import Case

    payload = {
        "base_checkout": _fixture_repo(),
        "repo_skeleton": "m.py\n",
        "known_files": ["m.py"],
        "regression_files": [],
        "exclude": [],
        "spec": {},
        "passed_at_base": [],
        "image": "swebench.eval.test.instance.hash",
        "issue": "off by one",
    }
    ground_truth = {"instance_id": "test__instance", "patch": ""}
    return Case(case_id="test_1776_instance", payload=payload, ground_truth=ground_truth)


def test_solve_and_grade_arm_build_returns_a_topology(tmp_path):
    from research.assay.suite import FULL
    from research.swebench.arms import swebench_solve_and_grade_arm

    arm = swebench_solve_and_grade_arm(
        name="solve_grade_test",
        role=FULL,
        models=["deterministic:test"],
        report_root=tmp_path / "reports",
        dataset_name="princeton-nlp/SWE-bench_Lite",
        grade_timeout_seconds=60,
        n=1,
        max_rounds=1,
    )
    case = _fixture_case()
    topo = arm.build(case)
    assert isinstance(topo, Topology)


def test_solve_and_grade_arm_registers_grader_producer(tmp_path):
    from research.assay.suite import FULL
    from research.swebench.arms import swebench_solve_and_grade_arm

    arm = swebench_solve_and_grade_arm(
        name="solve_grade_test",
        role=FULL,
        models=["deterministic:test"],
        report_root=tmp_path / "reports",
        dataset_name="princeton-nlp/SWE-bench_Lite",
        grade_timeout_seconds=60,
        n=1,
        max_rounds=1,
    )
    case = _fixture_case()
    topo = arm.build(case)
    emitted = {producer.kind: producer.emits for producer in topo.producers}
    assert "grader" in emitted, f"expected 'grader' producer kind; got {sorted(emitted)}"
    assert "GradeResult" in {event_type.__name__ for event_type in emitted["grader"]}


def test_solve_and_grade_suite_uses_log_projection_oracle(tmp_path):
    from research.assay.suite import FULL
    from research.swebench.oracles import SwebenchLogProjectionOracle
    from research.swebench.arms import swebench_solve_and_grade_arm
    from research.swebench.suite import swebench_solve_and_grade_suite

    arm = swebench_solve_and_grade_arm(
        name="solve_grade_test",
        role=FULL,
        models=["deterministic:test"],
        report_root=tmp_path / "reports",
        dataset_name="princeton-nlp/SWE-bench_Lite",
        grade_timeout_seconds=60,
    )
    case = _fixture_case()
    suite = swebench_solve_and_grade_suite(
        cases=[case],
        arms=[arm],
        control_arm="solve_grade_test",
    )
    assert isinstance(suite.oracle, SwebenchLogProjectionOracle)


def test_solve_and_grade_arm_and_suite_exported():
    from research.swebench import arms, suite as swebench_suite

    assert "swebench_solve_and_grade_arm" in arms.__all__
    assert "swebench_solve_and_grade_suite" in swebench_suite.__all__
