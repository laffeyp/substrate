# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the report's per-arm fields: reproduction agreement, resolves per call and recall."""

from __future__ import annotations

import pytest

from research.assay.report import build_report
from research.assay.run import UsageTotals
from research.tests.assay.case_results import case_result, finished_run, reported_suite
from substrate_assays.assay_format import Verdict

PASS, FAIL = Verdict.PASS, Verdict.FAIL


def _solver_line(*results, n_cases=1):
    suite = reported_suite("solver", control="solver", n_cases=n_cases)
    (line,) = build_report(suite, results).arms
    return line


def test_an_arm_carries_its_reproduction_agreement():
    line = _solver_line(
        case_result(PASS, reproduction="resolved"), case_result(FAIL, reproduction="reproduced")
    )

    assert line.repro_2x2 == {
        "resolved_and_passed": 1,
        "resolved_and_failed": 0,
        "reproduced_and_passed": 0,
        "reproduced_and_failed": 1,
    }
    assert line.repro_kappa == pytest.approx(1.0)
    assert line.repro_agreement_rate == pytest.approx(1.0)


def test_an_arm_without_reproductions_has_no_agreement():
    line = _solver_line(case_result(PASS), case_result(FAIL))

    assert line.repro_2x2 is None
    assert line.repro_kappa is None
    assert line.repro_agreement_rate is None


async def test_each_arm_keeps_its_own_reproductions_when_two_are_compared(tmp_path):
    root = await finished_run(tmp_path / "control")
    suite = reported_suite("control", "candidate", control="control", n_cases=4)
    results = []
    for i in range(4):
        verdict = PASS if i < 2 else FAIL
        results += [
            case_result(
                verdict, arm="control", case_id=f"c{i}", reproduction="reproduced", root=root
            ),
            case_result(PASS, arm="candidate", case_id=f"c{i}", reproduction="resolved"),
        ]

    control, candidate = build_report(suite, results).arms

    assert control.delta_vs_control is None
    assert control.repro_2x2 == {
        "resolved_and_passed": 0,
        "resolved_and_failed": 0,
        "reproduced_and_passed": 2,
        "reproduced_and_failed": 2,
    }
    assert control.repro_kappa == pytest.approx(0.0)
    assert control.repro_agreement_rate == pytest.approx(0.5)
    assert candidate.delta_vs_control is not None
    assert candidate.repro_2x2 == {
        "resolved_and_passed": 4,
        "resolved_and_failed": 0,
        "reproduced_and_passed": 0,
        "reproduced_and_failed": 0,
    }
    assert candidate.repro_kappa is None
    assert candidate.repro_agreement_rate == pytest.approx(1.0)


async def test_only_the_cases_both_arms_graded_are_compared(tmp_path):
    root = await finished_run(tmp_path / "control")
    suite = reported_suite("control", "candidate", control="control", n_cases=5)
    control = [PASS, FAIL, FAIL, PASS, Verdict.NO_VERDICT]
    candidate = [FAIL, PASS, PASS, PASS, PASS]
    results = [
        case_result(verdict, arm="control", case_id=f"c{i}", root=root)
        for i, verdict in enumerate(control)
    ] + [
        case_result(verdict, arm="candidate", case_id=f"c{i}")
        for i, verdict in enumerate(candidate)
    ]

    _, line = build_report(suite, results, graded_rate_floor=0.5).arms

    assert line.discordant_control_only == 1
    assert line.discordant_arm_only == 2
    assert line.delta_vs_control == pytest.approx(1 / 4)
    assert line.p_value == pytest.approx(1.0)


def test_resolves_per_call_divides_the_passes_by_the_calls():
    metered = UsageTotals(
        prompt_tokens=100, completion_tokens=50, inference_ms=1000, model_calls=3, estimated=False
    )

    line = _solver_line(case_result(PASS, usage=metered), case_result(PASS, trial=1, usage=metered))

    assert line.model_calls == 6
    assert line.resolve_per_call == pytest.approx(1 / 6)


def test_an_arm_that_called_no_model_has_no_resolves_per_call():
    line = _solver_line(case_result(PASS))

    assert line.model_calls == 0
    assert line.resolve_per_call is None


def test_recall_is_averaged_over_the_cells_that_carry_it():
    line = _solver_line(
        case_result(PASS, case_id="c0", recall_at_k=1.0, full_recall_at_k=True),
        case_result(PASS, case_id="c1", recall_at_k=0.5, full_recall_at_k=False),
        case_result(PASS, case_id="c2"),
        n_cases=3,
    )

    assert line.mean_recall_at_k == pytest.approx(0.75)
    assert line.full_recall_at_k_rate == pytest.approx(0.5)


def test_an_arm_whose_cells_carry_no_recall_has_none():
    line = _solver_line(case_result(PASS))

    assert line.mean_recall_at_k is None
    assert line.full_recall_at_k_rate is None


def test_the_reasons_of_ungraded_cells_are_counted():
    line = _solver_line(case_result(Verdict.NO_VERDICT, case_id="c0"), n_cases=2)

    assert line.verdict_counts == {"no_verdict": 1, "not_run": 1}
    assert line.reason_counts == {"harness_error": 1}
