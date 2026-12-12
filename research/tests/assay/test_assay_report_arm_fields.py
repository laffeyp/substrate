# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey

from __future__ import annotations

import pytest

from research.assay.oracle import EXTERNAL_GRADER, Result
from substrate.assay_format import Verdict
from research.assay.report import build_report
from research.assay.run import CaseResult, UsageTotals
from research.assay.suite import FULL, Arm, Case, Suite
from research.tests.assay.case_results import cr


def test_build_report_carries_repro_fields_when_data_present():
    # End-to-end pin: `build_report` propagates the 2x2 + kappa + agreement onto ArmReport.
    # One arm, no control comparison to muddy the signal.
    arm = Arm(name="solver", role=FULL, build=lambda _c: None)  # type: ignore[arg-type,return-value]
    suite = Suite(
        name="s",
        version="0.1",
        cases=(Case(case_id="c0", payload={}, ground_truth=None),),
        arms=(arm,),
        oracle=type("O", (), {"grade": lambda self, _r, _g: None})(),  # unused by build_report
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
    # A coding assay: no `reproduction` field on any CaseResult (default ""). The ArmReport's
    # repro_* fields stay None — coding readers see no phantom zeros in the number.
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
    results = [cr(True, ""), cr(False, "")]  # no repro column
    report = build_report(suite, results)
    (line,) = report.arms
    assert line.repro_2x2 is None
    assert line.repro_kappa is None
    assert line.repro_agreement_rate is None


def test_build_report_repro_fields_survive_the_paired_comparison_branch():
    # Sprint 158 review F4: the single-arm end-to-end test exercised only the control-arm
    # branch of build_report (which SKIPS McNemar + bootstrap), so it never proved the repro
    # fields survive the paired-comparison path. This test uses two arms (control + candidate)
    # both carrying repro data — verifies neither arm's repro_2x2/kappa/agreement is clobbered
    # when delta/CI/verdict computation runs alongside the aggregation.
    #
    # Uses the same _has_committed_record monkeypatch trick as test_assay_cells.py — the point
    # of this test is the aggregation path through build_report, NOT the conformance guard.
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
        # Control: 2 pass with REPRODUCED (agree_neg failure — should be reproduced_and_failed),
        # 2 fail with REPRODUCED (also reproduced_and_failed). Repro anti-correlated with pass.
        # Candidate: 4/4 pass with RESOLVED (agree_pos — resolved_and_passed).
        results = []
        for i in range(4):
            results.append(cr(passed=(i < 2), repro="reproduced", arm="control", case_id=f"c{i}"))
            results.append(cr(passed=True, repro="resolved", arm="candidate", case_id=f"c{i}"))
        report = build_report(suite, results)
        by_name = {a.arm: a for a in report.arms}

        # The candidate arm's delta path fires (control ran, arm != control, both complete) —
        # AND the repro fields are populated correctly.
        cand = by_name["candidate"]
        assert cand.delta_vs_control is not None  # paired comparison ran
        assert cand.repro_2x2 == {
            "resolved_and_passed": 4,
            "resolved_and_failed": 0,
            "reproduced_and_passed": 0,
            "reproduced_and_failed": 0,
        }
        # All-one-cell: chance agreement = 100%, kappa undefined per Cohen 1960.
        assert cand.repro_kappa is None
        assert cand.repro_agreement_rate == pytest.approx(1.0)

        # The control arm skips delta but STILL populates repro fields — it's an arm like any
        # other for the aggregation, just not the target of the paired comparison.
        ctrl = by_name["control"]
        assert ctrl.delta_vs_control is None  # control-vs-control not computed
        assert ctrl.repro_2x2 == {
            "resolved_and_passed": 0,
            "resolved_and_failed": 0,
            "reproduced_and_passed": 2,
            "reproduced_and_failed": 2,
        }
        # a=0, b=0, c=2, d=2, n=4. p_o = (a+d)/n = 0.5. Row marginals: row1=0, row2=4;
        # col marginals: col1=2, col2=2. p_e = (0*2 + 4*2)/16 = 0.5. κ = (0.5 - 0.5)/(1 - 0.5)
        # = 0.0 — no information beyond chance (repro constantly says REPRODUCED so it can't
        # predict pass vs fail). 1 - p_e = 0.5 ≠ 0, so κ is defined, not None.
        assert ctrl.repro_kappa == pytest.approx(0.0)
        assert ctrl.repro_agreement_rate == pytest.approx(0.5)
    finally:
        monkeypatch.undo()


def test_arm_report_resolve_per_call_efficiency_field():
    # Sprint 159: `resolve_per_call = passes / model_calls` is the secondary endpoint the
    # sprint 160 writeup uses to distinguish mechanism-driven gains from compute-driven ones
    # (Kapoor & Narayanan 2024). Verify: (a) computed correctly on measured runs, (b) `None`
    # when no calls were made (salvage/fail cell chain — 0/0 would ZeroDivisionError).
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
    # Two trials of the same case, both passing (pass^k=1 collapses to one cell pass), 3 model
    # calls each -> passes=1 (one case, cell passed all trials) / calls=6 (summed across
    # trials) = 1/6. `passes` is the cell-collapsed count `build_report` uses, not the raw
    # per-trial pass count.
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

    # Zero-call arm (a salvage-only run producing no metered calls) -> resolve_per_call is None,
    # not a ZeroDivisionError.
    zero = cr(True, "")  # UsageTotals(0,0,0,0,False) via cr's stub
    report_zero = build_report(suite, [zero])
    (line_zero,) = report_zero.arms
    assert line_zero.model_calls == 0
    assert line_zero.resolve_per_call is None


# F2 fix (review 2026-08-08): per-arm recall aggregation on ArmReport.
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

    # Three cells: recall 1.0/full=True, 0.5/full=False, None/None (no-signal cell).
    # Mean recall = (1.0 + 0.5) / 2 = 0.75 (None excluded from the mean).
    # Full recall rate = 1 of 2 = 0.5 (None excluded).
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
    # A coding arm — no cell carries recall — leaves both fields None so a reader distinguishes
    # "no signal" from "signal was zero".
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
    report = build_report(suite, [cr(True, "")])  # coding-style: no recall on the Result
    (line,) = report.arms
    assert line.mean_recall_at_k is None
    assert line.full_recall_at_k_rate is None
