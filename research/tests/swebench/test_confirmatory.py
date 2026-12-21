# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the rows, the sets of arms, the order of instances and the check of the models."""

from __future__ import annotations

import httpx
import pytest

from research.assay.oracle import EXTERNAL_GRADER, Result
from research.assay.run import CellOutcome, UsageTotals
from research.assay.suite import Arm, Case
from research.swebench.confirmatory import (
    build_arms_for_mode,
    interleave_by_repo,
    preflight_models,
    shape_row,
)
from substrate_assays.assay_format import CellSource, Verdict

_USAGE = UsageTotals(10, 5, 7, 2, True)


def _outcome(source, **fields):
    arm = Arm(name="full", build=lambda case: None, role="full")
    case = Case(case_id="a_1776_a-1", payload={}, ground_truth={"instance_id": "a__a-1"})
    return CellOutcome(arm=arm, case=case, trial=0, source=source, root="records/x", **fields)


def _result(verdict, **fields):
    return Result(
        score=0.0,
        metric="resolved",
        oracle_class=EXTERNAL_GRADER,
        replayable=False,
        verdict=verdict,
        **fields,
    )


def _arms(tmp_path, mode, **options):
    asked = {
        "models": ["strong"],
        "arm_name": "swebench_solver",
        "role": "full",
        "draft_count": 3,
        "ensemble": ["a", "b"],
        "matched_compute_calls": 9,
        "reproduction_count": 1,
        "scratch": tmp_path,
        "dataset": "d",
        "control_arm": "swebench_solver",
    }
    return build_arms_for_mode(arms_mode=mode, **{**asked, **options})


def test_the_row_of_a_run_holds_its_verdict_and_its_cost():
    result = _result(Verdict.PASS, detail="resolved", recall_at_k=0.5, full_recall_at_k=False)

    row = shape_row(
        _outcome(CellSource.RUN, result=result, usage=_USAGE, elapsed_ms=40, reproduction="other"),
        "fp",
        "run-1",
    )

    assert list(row.items()) == [
        ("arm", "full"),
        ("role", "full"),
        ("case_id", "a_1776_a-1"),
        ("trial", 0),
        ("verdict", "pass"),
        ("reason", ""),
        ("passed", True),
        ("source", "run"),
        ("detail", "resolved"),
        ("elapsed_ms", 40),
        ("root", "records/x"),
        ("config_fp", "fp"),
        ("run_id", "run-1"),
        ("prompt_tokens", 10),
        ("completion_tokens", 5),
        ("inference_ms", 7),
        ("model_calls", 2),
        ("estimated", True),
        ("reproduction", "other"),
        ("recall_at_k", 0.5),
        ("full_recall_at_k", False),
    ]


def test_the_row_of_an_old_record_holds_no_cost():
    row = shape_row(_outcome(CellSource.SALVAGE, result=_result(Verdict.FAIL)), "fp", "run-1")

    assert (row["source"], row["verdict"]) == ("salvage", "fail")
    cost = ("elapsed_ms", "prompt_tokens", "completion_tokens", "inference_ms", "model_calls")
    assert [row[key] for key in cost] == [None] * 5


@pytest.mark.parametrize(
    ("result", "reason"),
    [
        (_result(Verdict.NO_VERDICT, reason="timed_out"), "timed_out"),
        (_result(Verdict.NO_VERDICT, detail="grade reason=docker_error"), "docker_error"),
        (_result(Verdict.NO_VERDICT, detail="nothing said"), "harness_error"),
        (_result(Verdict.FAIL, detail="nothing said"), ""),
    ],
)
def test_a_cell_without_a_verdict_says_why(result, reason):
    row = shape_row(_outcome(CellSource.RUN, result=result, usage=_USAGE), "fp", "run-1")

    assert row["reason"] == reason


def test_the_row_of_a_refused_cell_names_the_firewall():
    refused = _outcome(
        CellSource.ERROR,
        exception=ValueError("shares files"),
        exception_reason="firewall_violation:grade leak",
    )

    row = shape_row(refused, "fp", "run-1")

    assert (row["verdict"], row["reason"]) == ("no_verdict", "firewall_violation")
    assert row["detail"] == "firewall_violation:grade leak: ValueError: shares files"
    assert row["estimated"] is False


def test_the_solver_mode_has_one_arm(tmp_path):
    arms, parameters, control = _arms(tmp_path, "solver")

    assert [(arm.name, arm.role) for arm in arms] == [("swebench_solver", "full")]
    assert parameters == {"swebench_solver": {"models": ["strong"], "n": 3, "max_rounds": 2}}
    assert control == "swebench_solver"


def test_the_first_pass_has_the_ensemble(tmp_path):
    arms, parameters, control = _arms(tmp_path, "pass1")

    assert [(arm.name, arm.role) for arm in arms] == [("n_drafts_repair_ensemble", "full")]
    assert parameters == {
        "n_drafts_repair_ensemble": {"models": ["a", "b"], "n": 2, "max_rounds": 2}
    }
    assert control == "n_drafts_repair_ensemble"


@pytest.mark.parametrize("mode", ["matrix", "solve_and_grade"])
def test_the_matrix_has_six_arms(tmp_path, mode):
    arms, parameters, control = _arms(tmp_path, mode)

    assert [(arm.name, arm.role) for arm in arms] == [
        ("single_draft_baseline", "baseline"),
        ("n_drafts_no_correction", "ablation"),
        ("n_drafts_repair", "full"),
        ("n_drafts_repair_ensemble", "full"),
        ("baseline_matched_compute", "baseline"),
        ("tool_loop_container", "ablation"),
    ]
    assert parameters == {
        "single_draft_baseline": {"models": ["strong"], "n": 1, "max_rounds": 1},
        "n_drafts_no_correction": {"models": ["strong"], "n": 3, "max_rounds": 1},
        "n_drafts_repair": {"models": ["strong"], "n": 3, "max_rounds": 2},
        "n_drafts_repair_ensemble": {"models": ["a", "b"], "n": 2, "max_rounds": 2},
        "baseline_matched_compute": {"models": ["strong"], "n": 9, "max_rounds": 1},
        "tool_loop_container": {"models": ["strong"], "max_steps": 8},
    }
    assert control == "single_draft_baseline"


def test_the_matrix_takes_the_control_it_is_given(tmp_path):
    _arms_built, _parameters, control = _arms(tmp_path, "matrix", control_arm="n_drafts_repair")

    assert control == "n_drafts_repair"


@pytest.mark.parametrize(
    ("mode", "options", "refusal"),
    [
        ("pass1", {"ensemble": []}, "SWEBENCH_ENSEMBLE=<comma-sep models>"),
        ("matrix", {"ensemble": []}, "SWEBENCH_ARMS=matrix requires SWEBENCH_ENSEMBLE"),
        ("matrix", {"matched_compute_calls": 0}, "SWEBENCH_ARMS=matrix requires SWEBENCH_K"),
        ("heavy", {}, "'heavy' unknown — one of solver"),
    ],
)
def test_a_mode_that_lacks_what_it_needs_stops_the_run(tmp_path, mode, options, refusal):
    with pytest.raises(SystemExit, match=refusal):
        _arms(tmp_path, mode, **options)


def test_the_instances_take_turns_by_repository():
    instances = [{"repo": repo, "id": number} for number, repo in enumerate(["b", "b", "b", "a"])]

    ordered = interleave_by_repo(instances)

    assert [instance["id"] for instance in ordered] == [3, 0, 1, 2]


def test_a_dead_model_stops_the_run_before_it_starts(monkeypatch, capsys):
    monkeypatch.delenv("SWEBENCH_SKIP_MODEL_PREFLIGHT", raising=False)

    def post(_url, json, timeout):
        if json["model"] == "gone":
            raise httpx.ConnectError("refused")
        return httpx.Response(200 if json["model"] == "well" else 404)

    monkeypatch.setattr(httpx, "post", post)

    with pytest.raises(SystemExit, match=r"2 dead model\(s\)"):
        preflight_models(["well", "absent", "gone"])

    assert capsys.readouterr().out.splitlines() == [
        "model pre-flight: pinging 3 declared model(s)...",
        "  well: ok",
        "  absent: HTTP 404 — DEAD",
        "  gone: ConnectError('refused') — DEAD",
    ]
