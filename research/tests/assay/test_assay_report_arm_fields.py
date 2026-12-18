# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the report's per-arm fields: reproduction agreement, resolves per call and recall."""

from __future__ import annotations

import pytest

from research.assay.oracle import EXTERNAL_GRADER, Result
from substrate.evaluation.assay_format import Verdict
from research.assay.report import build_report
from research.assay.run import CaseResult, UsageTotals
from research.assay.suite import FULL, Arm, Case, Suite
from research.tests.assay.case_results import cr


def test_build_report_carries_repro_fields_when_data_present():
    arm = Arm(name="solver", role=FULL, build=lambda _c: None)  # type: ignore[arg-type,return-value]
    suite = Suite(
        name="s",
        version="0.1",
        cases=(Case(case_id="c0", payload={}, ground_truth=None),),
        arms=(arm,),
        oracle=type("O", (), {"grade": lambda self, _r, _g: None})(),
        control_arm="solver",
        primary_metric="resolved",
        null_rule="",
    )
    results = [
        cr(True, "resolved", case_id="c0"),
        cr(False, "reproduced", case_id="c0"),
    ]
    report = build_report(suite, results)
    (line,) = report.arms
    assert line.repro_2x2 == {
        "resolved_and_passed": 1,
        "resolved_and_failed": 0,
        "reproduced_and_passed": 0,
        "reproduced_and_failed": 1,
    }
    assert line.repro_kappa == pytest.approx(1.0)
    assert line.repro_agreement_rate == pytest.approx(1.0)


def test_build_report_repro_fields_stay_none_on_coding_style_data():
    arm = Arm(name="solver", role=FULL, build=lambda _c: None)  # type: ignore[arg-type,return-value]
    suite = Suite(
        name="s",
        version="0.1",
        cases=(Case(case_id="c0", payload={}, ground_truth=None),),
        arms=(arm,),
        oracle=type("O", (), {"grade": lambda self, _r, _g: None})(),
        control_arm="solver",
        primary_metric="resolved",
        null_rule="",
    )
    results = [cr(True, ""), cr(False, "")]
    report = build_report(suite, results)
    (line,) = report.arms
    assert line.repro_2x2 is None
    assert line.repro_kappa is None
    assert line.repro_agreement_rate is None


def test_build_report_repro_fields_survive_the_paired_comparison_branch():
    monkeypatch = pytest.MonkeyPatch()
    monkeypatch.setattr("research.assay.control_check._has_committed_record", lambda _root: True)
    try:
        arm_control = Arm(name="control", role="baseline", build=lambda _c: None)  # type: ignore[arg-type,return-value]
        arm_cand = Arm(name="candidate", role=FULL, build=lambda _c: None)  # type: ignore[arg-type,return-value]
        cases = tuple(Case(case_id=f"c{i}", payload={}, ground_truth=None) for i in range(4))
        suite = Suite(
            name="s",
            version="0.1",
            cases=cases,
            arms=(arm_control, arm_cand),
            oracle=type("O", (), {"grade": lambda self, _r, _g: None})(),
            control_arm="control",
            primary_metric="resolved",
            null_rule="",
        )
        results = []
        for i in range(4):
            results.append(cr(passed=(i < 2), repro="reproduced", arm="control", case_id=f"c{i}"))
            results.append(cr(passed=True, repro="resolved", arm="candidate", case_id=f"c{i}"))
        report = build_report(suite, results)
        by_name = {a.arm: a for a in report.arms}

        cand = by_name["candidate"]
        assert cand.delta_vs_control is not None
        assert cand.repro_2x2 == {
            "resolved_and_passed": 4,
            "resolved_and_failed": 0,
            "reproduced_and_passed": 0,
            "reproduced_and_failed": 0,
        }
        assert cand.repro_kappa is None
        assert cand.repro_agreement_rate == pytest.approx(1.0)

        ctrl = by_name["control"]
        assert ctrl.delta_vs_control is None
        assert ctrl.repro_2x2 == {
            "resolved_and_passed": 0,
            "resolved_and_failed": 0,
            "reproduced_and_passed": 2,
            "reproduced_and_failed": 2,
        }
        assert ctrl.repro_kappa == pytest.approx(0.0)
        assert ctrl.repro_agreement_rate == pytest.approx(0.5)
    finally:
        monkeypatch.undo()


def test_arm_report_resolve_per_call_efficiency_field():
    arm = Arm(name="solver", role=FULL, build=lambda _c: None)  # type: ignore[arg-type,return-value]
    suite = Suite(
        name="s",
        version="0.1",
        cases=(Case(case_id="c0", payload={}, ground_truth=None),),
        arms=(arm,),
        oracle=type("O", (), {"grade": lambda self, _r, _g: None})(),
        control_arm="solver",
        primary_metric="resolved",
        null_rule="",
    )
    metered = CaseResult(
        arm="solver",
        role=FULL,
        case_id="c0",
        trial=0,
        result=Result(
            verdict=Verdict.PASS,
            score=1.0,
            metric="r",
            oracle_class=EXTERNAL_GRADER,
            replayable=False,
        ),
        usage=UsageTotals(
            prompt_tokens=100,
            completion_tokens=50,
            inference_ms=1000,
            model_calls=3,
            estimated=False,
        ),
        elapsed_ms=2000,
        root="",
    )
    metered2 = CaseResult(
        arm="solver",
        role=FULL,
        case_id="c0",
        trial=1,
        result=Result(
            verdict=Verdict.PASS,
            score=1.0,
            metric="r",
            oracle_class=EXTERNAL_GRADER,
            replayable=False,
        ),
        usage=UsageTotals(
            prompt_tokens=100,
            completion_tokens=50,
            inference_ms=1000,
            model_calls=3,
            estimated=False,
        ),
        elapsed_ms=2000,
        root="",
    )
    report = build_report(suite, [metered, metered2])
    (line,) = report.arms
    assert line.resolve_per_call == pytest.approx(1 / 6)
    assert line.model_calls == 6

    zero = cr(True, "")
    report_zero = build_report(suite, [zero])
    (line_zero,) = report_zero.arms
    assert line_zero.model_calls == 0
    assert line_zero.resolve_per_call is None


def test_arm_report_mean_recall_and_full_recall_rate_aggregation():
    from research.assay.oracle import Result as _R

    arm = Arm(name="solver", role=FULL, build=lambda _c: None)  # type: ignore[arg-type,return-value]
    suite = Suite(
        name="s",
        version="0.1",
        cases=(
            Case(case_id="c0", payload={}, ground_truth=None),
            Case(case_id="c1", payload={}, ground_truth=None),
            Case(case_id="c2", payload={}, ground_truth=None),
        ),
        arms=(arm,),
        oracle=type("O", (), {"grade": lambda self, _r, _g: None})(),
        control_arm="solver",
        primary_metric="resolved",
        null_rule="",
    )

    def _cr_r(cid: str, recall: float | None, full: bool | None):
        return CaseResult(
            arm="solver",
            role=FULL,
            case_id=cid,
            trial=0,
            result=_R(
                verdict=Verdict.PASS,
                score=1.0,
                metric="r",
                oracle_class=EXTERNAL_GRADER,
                replayable=False,
                recall_at_k=recall,
                full_recall_at_k=full,
            ),
            usage=UsageTotals(0, 0, 0, 0, False),
            elapsed_ms=0,
            root="",
        )

    results = [
        _cr_r("c0", 1.0, True),
        _cr_r("c1", 0.5, False),
        _cr_r("c2", None, None),
    ]
    report = build_report(suite, results)
    (line,) = report.arms
    assert line.mean_recall_at_k == pytest.approx(0.75)
    assert line.full_recall_at_k_rate == pytest.approx(0.5)


def test_arm_report_recall_fields_none_when_no_cells_carry_recall():
    arm = Arm(name="solver", role=FULL, build=lambda _c: None)  # type: ignore[arg-type,return-value]
    suite = Suite(
        name="s",
        version="0.1",
        cases=(Case(case_id="c0", payload={}, ground_truth=None),),
        arms=(arm,),
        oracle=type("O", (), {"grade": lambda self, _r, _g: None})(),
        control_arm="solver",
        primary_metric="resolved",
        null_rule="",
    )
    report = build_report(suite, [cr(True, "")])
    (line,) = report.arms
    assert line.mean_recall_at_k is None
    assert line.full_recall_at_k_rate is None
