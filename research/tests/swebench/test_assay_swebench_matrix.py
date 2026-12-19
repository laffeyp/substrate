# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The SWE-bench matrix wiring — suite assembly + arm topology build (no Docker, no model)."""

from substrate.topology.definition import Topology
import pytest

from research.assay.suite import BASELINE, FULL
from research.swebench.matrix import (
    container_arm,
    host_arm,
    swebench_matrix_suite,
    swebench_repair_arm,
)


def _inst():
    return {
        "instance_id": "pallets__flask-4045",
        "repo": "pallets/flask",
        "base_commit": "abc",
        "problem_statement": "fix the bug",
        "test_patch": "",
        "patch": "",
        "FAIL_TO_PASS": "[]",
    }


def test_matrix_suite_assembles_with_both_arms(tmp_path):
    arms = [host_arm("host", BASELINE, model="m"), container_arm("container", FULL, model="m")]
    suite = swebench_matrix_suite(
        [_inst()], arms, report_root=str(tmp_path), dataset_name="d", control_arm="host"
    )
    assert [a.name for a in suite.arms] == ["host", "container"]
    assert suite.control_arm == "host" and suite.equivalence_margin == 0.2
    assert suite.cases[0].case_id == "pallets_1776_flask-4045"
    assert suite.cases[0].ground_truth["instance_id"] == "pallets__flask-4045"


def test_arm_build_returns_a_topology_without_io(tmp_path):
    suite = swebench_matrix_suite(
        [_inst()],
        [host_arm("host", BASELINE, model="m")],
        report_root=str(tmp_path),
        dataset_name="d",
        control_arm="host",
    )
    topo = suite.arms[0].build(suite.cases[0])
    assert isinstance(topo, Topology)


def test_sprint_159_matrix_names_and_roles():
    arms = [
        swebench_repair_arm("single", models=["m"], n=1, max_rounds=1, role="baseline"),
        swebench_repair_arm("no_correction", models=["m"], n=3, max_rounds=1, role="ablation"),
        swebench_repair_arm("ensemble", models=["m1", "m2", "m3"], n=3, max_rounds=2, role="full"),
        swebench_repair_arm("matched", models=["m_strong"], n=9, max_rounds=1, role="baseline"),
    ]
    assert [a.name for a in arms] == ["single", "no_correction", "ensemble", "matched"]
    assert [a.role for a in arms] == ["baseline", "ablation", "full", "baseline"]


def test_swebench_repair_arm_rejects_zero_n():
    with pytest.raises(ValueError, match="n must be >= 1"):
        swebench_repair_arm("bad", models=["m"], n=0, max_rounds=1)


def test_swebench_repair_arm_default_role_is_full():
    arm = swebench_repair_arm("x", models=["m"], n=1, max_rounds=1)
    assert arm.role == "full"


def _payload_for_test():
    return {
        "base_checkout": "/tmp/does-not-exist",
        "issue": "test issue",
        "repo_skeleton": "",
        "known_files": set(),
        "image": "img",
        "spec": None,
        "regression_files": (),
        "passed_at_base": (),
        "exclude": (),
        "skip_base_pytest": True,
    }


def _case_for_test():
    from research.assay.suite import Case

    inst = _inst()
    return Case(
        case_id="pallets_1776_flask-4045",
        payload=_payload_for_test(),
        ground_truth=inst,
    )


def test_matrix_arms_dispatch_light_topology_producer_kinds_omit_select_exec():
    case = _case_for_test()
    arms = [
        swebench_repair_arm("single", models=["m"], n=1, max_rounds=1, role="baseline"),
        swebench_repair_arm("no_correction", models=["m"], n=3, max_rounds=1, role="ablation"),
        swebench_repair_arm("ensemble", models=["m1", "m2", "m3"], n=3, max_rounds=2, role="full"),
        swebench_repair_arm("matched", models=["m_strong"], n=9, max_rounds=1, role="baseline"),
    ]
    for arm in arms:
        topo = arm.build(case)
        kinds = [producer.kind for producer in topo.producers]
        assert "select_exec" not in kinds, (
            f"arm {arm.name!r} declared a select_exec producer — the heavy topology leaked "
            "back into the matrix. Design v3 §'The five-arm matrix' forbids this at the gate."
        )


def test_container_arm_dispatches_distinct_topology_shape():
    arm = container_arm("tool_loop_container", role="ablation", model="m", max_steps=8)
    case = _case_for_test()
    topo = arm.build(case)
    kinds = [producer.kind for producer in topo.producers]
    assert kinds == ["solve"], (
        f"container_arm should declare exactly the 'solve' producer; got {kinds}. "
        "A leak of repair topology producers here means the matrix's structurally distinct arm "
        "silently became another parameterized wrapper — F8 regressed."
    )


def test_include_test_selection_parameter_retired():
    import inspect

    from research.swebench.matrix import (
        _build_solver_arm_from_payload,
        swebench_repair_arm,
    )

    sig_build = inspect.signature(_build_solver_arm_from_payload)
    sig_arm = inspect.signature(swebench_repair_arm)
    assert "include_test_selection" not in sig_build.parameters, (
        "_build_solver_arm_from_payload must not carry the retired include_test_selection "
        "parameter. See Sprint 199b (S7b) and _deprecated/README.md."
    )
    assert "include_test_selection" not in sig_arm.parameters, (
        "swebench_repair_arm must not carry the retired include_test_selection parameter."
    )
