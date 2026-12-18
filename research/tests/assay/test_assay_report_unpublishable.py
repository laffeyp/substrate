# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that the report names each arm whose graded rate falls below the pre-registered floor."""

import pytest

from substrate.evaluation.assay_format import Verdict
from research.assay.report import build_report
from research.tests.assay.case_results import cr_verdict, floor_suite


def test_report_unpublishable_empty_by_default_no_floor_passed():
    suite = floor_suite("solver", n_cases=10)
    results = [cr_verdict(Verdict.PASS, arm="control", case_id=f"c{i}") for i in range(10)]
    results += [cr_verdict(Verdict.PASS, arm="solver", case_id=f"c{i}") for i in range(7)]
    results += [cr_verdict(Verdict.NO_VERDICT, arm="solver", case_id=f"c{i}") for i in range(7, 10)]

    report = build_report(suite, results)
    assert report.unpublishable == ()
    solver = next(a for a in report.arms if a.arm == "solver")
    assert solver.delta_pass_k is None
    assert solver.equivalence is None


def test_report_unpublishable_names_below_floor_arm():
    suite = floor_suite("solver", n_cases=10)
    results = [cr_verdict(Verdict.PASS, arm="control", case_id=f"c{i}") for i in range(10)]
    results += [cr_verdict(Verdict.PASS, arm="solver", case_id=f"c{i}") for i in range(7)]
    results += [cr_verdict(Verdict.NO_VERDICT, arm="solver", case_id=f"c{i}") for i in range(7, 10)]

    report = build_report(suite, results, graded_rate_floor=0.8)
    assert len(report.unpublishable) == 1
    entry = report.unpublishable[0]
    assert entry.arm == "solver"
    assert entry.graded_rate == pytest.approx(0.7)
    assert entry.threshold == pytest.approx(0.8)
    assert "below pre-registered floor" in entry.reason
    assert "NO_VERDICT" in entry.reason
    assert "not confirmatory" in entry.reason

    solver = next(a for a in report.arms if a.arm == "solver")
    assert solver.delta_pass_k is None
    assert solver.equivalence is None


def test_report_unpublishable_empty_when_all_arms_meet_floor():
    suite = floor_suite("solver", n_cases=10)
    results = [cr_verdict(Verdict.PASS, arm="control", case_id=f"c{i}") for i in range(6)]
    results += [cr_verdict(Verdict.FAIL, arm="control", case_id=f"c{i}") for i in range(6, 10)]
    results += [cr_verdict(Verdict.PASS, arm="solver", case_id=f"c{i}") for i in range(4)]
    results += [cr_verdict(Verdict.FAIL, arm="solver", case_id=f"c{i}") for i in range(4, 7)]
    results += [cr_verdict(Verdict.NO_VERDICT, arm="solver", case_id=f"c{i}") for i in range(7, 10)]

    report = build_report(suite, results, graded_rate_floor=0.5)
    assert report.unpublishable == ()
    solver = next(a for a in report.arms if a.arm == "solver")
    assert solver.graded_rate == pytest.approx(0.7)


def test_report_unpublishable_lists_every_below_floor_arm():
    suite = floor_suite("solver_a", "solver_b", n_cases=10)
    results = [cr_verdict(Verdict.PASS, arm="control", case_id=f"c{i}") for i in range(10)]
    results += [cr_verdict(Verdict.PASS, arm="solver_a", case_id=f"c{i}") for i in range(5)]
    results += [
        cr_verdict(Verdict.NO_VERDICT, arm="solver_a", case_id=f"c{i}") for i in range(5, 10)
    ]
    results += [cr_verdict(Verdict.PASS, arm="solver_b", case_id=f"c{i}") for i in range(6)]
    results += [
        cr_verdict(Verdict.NO_VERDICT, arm="solver_b", case_id=f"c{i}") for i in range(6, 10)
    ]

    report = build_report(suite, results, graded_rate_floor=0.8)
    unpub_arms = sorted(e.arm for e in report.unpublishable)
    assert unpub_arms == ["solver_a", "solver_b"]
    for entry in report.unpublishable:
        assert entry.threshold == pytest.approx(0.8)
        assert entry.graded_rate < 0.8


def test_report_unpublishable_covers_control_arm_when_control_falls_short():
    suite = floor_suite("solver", n_cases=10)
    results = [cr_verdict(Verdict.PASS, arm="control", case_id=f"c{i}") for i in range(6)]
    results += [
        cr_verdict(Verdict.NO_VERDICT, arm="control", case_id=f"c{i}") for i in range(6, 10)
    ]
    results += [cr_verdict(Verdict.PASS, arm="solver", case_id=f"c{i}") for i in range(10)]

    report = build_report(suite, results, graded_rate_floor=0.8)
    unpub_arms = sorted(e.arm for e in report.unpublishable)
    assert "control" in unpub_arms
    solver = next(a for a in report.arms if a.arm == "solver")
    assert solver.delta_pass_k is None


def test_report_unpublishable_reason_string_contains_the_arithmetic():
    suite = floor_suite("solver", n_cases=10)
    results = [cr_verdict(Verdict.PASS, arm="control", case_id=f"c{i}") for i in range(10)]
    results += [cr_verdict(Verdict.PASS, arm="solver", case_id=f"c{i}") for i in range(6)]
    results += [cr_verdict(Verdict.NO_VERDICT, arm="solver", case_id=f"c{i}") for i in range(6, 10)]

    report = build_report(suite, results, graded_rate_floor=0.8)
    entry = report.unpublishable[0]
    assert "6 of 10" in entry.reason
    assert "0.600" in entry.reason
    assert "0.800" in entry.reason
    assert "4 cells" in entry.reason
