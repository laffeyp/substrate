# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The SWE-bench matrix wiring — suite assembly + arm topology build (no Docker, no model)."""

import inspect

import pytest

from example_topologies.recorded_events import recorded
from research.assay.suite import BASELINE, FULL, Case
from research.swebench.matrix import (
    Backend,
    BackendWithGrade,
    container_arm,
    host_arm,
    ollama_quota_from_environment,
    swebench_matrix_suite,
    swebench_repair_arm,
)
from research.swebench.solver.assemble import SwebenchRepair
from research.swebench.solver.firewall import FirewallViolationError
from research.swebench.solver.records import GradeResult, SelectedPatch

_INSTANCE = {
    "instance_id": "pallets__flask-4045",
    "repo": "pallets/flask",
    "base_commit": "abc",
    "problem_statement": "fix the bug",
    "test_patch": "",
    "patch": "",
    "FAIL_TO_PASS": "[]",
}

_PAYLOAD = {
    "base_checkout": "/tmp/does-not-exist",
    "issue": "test issue",
    "repo_skeleton": "",
    "known_files": [],
    "image": "img",
    "spec": {},
    "regression_files": [],
    "passed_at_base": [],
    "exclude": [],
    "skip_base_pytest": True,
}


def _case(payload=_PAYLOAD, **instance):
    return Case(
        case_id="pallets_1776_flask-4045",
        payload=payload,
        ground_truth={**_INSTANCE, **instance},
    )


def _matrix_arms():
    return [
        swebench_repair_arm("single", models=["m"], n=1, max_rounds=1, role="baseline"),
        swebench_repair_arm("no_correction", models=["m"], n=3, max_rounds=1, role="ablation"),
        swebench_repair_arm("ensemble", models=["m1", "m2", "m3"], n=3, max_rounds=2, role="full"),
        swebench_repair_arm("matched", models=["m_strong"], n=9, max_rounds=1, role="baseline"),
    ]


def test_matrix_suite_assembles_with_both_arms(tmp_path):
    arms = [host_arm("host", BASELINE, model="m"), container_arm("container", FULL, model="m")]

    suite = swebench_matrix_suite(
        [_INSTANCE], arms, report_root=str(tmp_path), dataset_name="d", control_arm="host"
    )

    assert [arm.name for arm in suite.arms] == ["host", "container"]
    assert suite.control_arm == "host" and suite.equivalence_margin == 0.2
    assert suite.cases[0].case_id == "pallets_1776_flask-4045"
    assert suite.cases[0].ground_truth["instance_id"] == "pallets__flask-4045"


def test_a_host_arm_builds_a_backend_without_io():
    assert isinstance(host_arm("host", BASELINE, model="m").build(_case()), Backend)


def test_the_repair_arms_keep_their_names_and_roles():
    arms = _matrix_arms()

    assert [arm.name for arm in arms] == ["single", "no_correction", "ensemble", "matched"]
    assert [arm.role for arm in arms] == ["baseline", "ablation", "full", "baseline"]


def test_swebench_repair_arm_rejects_zero_n():
    with pytest.raises(ValueError, match="n must be >= 1"):
        swebench_repair_arm("bad", models=["m"], n=0, max_rounds=1)


def test_swebench_repair_arm_default_role_is_full():
    assert swebench_repair_arm("x", models=["m"], n=1, max_rounds=1).role == "full"


def test_a_repair_arm_builds_the_repair_and_no_selection_by_tests():
    for arm in _matrix_arms():
        repair = arm.build(_case())

        assert isinstance(repair, SwebenchRepair)
        assert "select_exec" not in [producer.kind for producer in repair.producers]


def test_a_repair_arm_refuses_a_leaking_instance():
    (arm, *_others) = _matrix_arms()

    with pytest.raises(FirewallViolationError, match="pallets__flask-4045"):
        arm.build(_case(FAIL_TO_PASS=["tests/test_x.py::test_y"]))


def test_a_repair_arm_refuses_a_case_that_was_not_prepared():
    (arm, *_others) = _matrix_arms()

    with pytest.raises(ValueError, match="`case.payload` is empty"):
        arm.build(_case(payload={}))


def test_container_arm_declares_only_the_solver():
    arm = container_arm("tool_loop_container", role="ablation", model="m", max_steps=8)

    assert [producer.kind for producer in arm.build(_case()).producers] == ["solve"]


def test_include_test_selection_parameter_retired():
    assert "include_test_selection" not in inspect.signature(swebench_repair_arm).parameters


async def test_a_backend_records_the_patch_it_is_given(tmp_path):
    await Backend(lambda: "diff").run(tmp_path)

    assert recorded(tmp_path, SelectedPatch) == [
        SelectedPatch(slot=0, model_patch="diff", reason="backend")
    ]


async def test_a_backend_with_a_grade_ends_on_the_grade(tmp_path):
    backend = BackendWithGrade(
        lambda: "",
        instance_id="pallets__flask-4045",
        dataset_name="d",
        model_name="substrate",
        run_id="test-run",
        report_dir=tmp_path / "reports",
        grade_timeout_seconds=60,
    )

    await backend.run(tmp_path / "run")

    assert recorded(tmp_path / "run", GradeResult) == [
        GradeResult(instance_id="pallets__flask-4045", verdict="fail", reason="")
    ]


@pytest.mark.parametrize(("tier", "at_once"), [("free", 1), ("pro", 3), ("MAX", 10), ("local", 16)])
def test_a_tier_of_ollama_has_its_quota(monkeypatch, tier, at_once):
    monkeypatch.setenv("SWEBENCH_OLLAMA_TIER", tier)

    assert ollama_quota_from_environment().max_concurrent_per_model == at_once


def test_an_unknown_tier_of_ollama_stops_the_run(monkeypatch):
    monkeypatch.setenv("SWEBENCH_OLLAMA_TIER", "gold")

    with pytest.raises(SystemExit, match="must be one of free"):
        ollama_quota_from_environment()
