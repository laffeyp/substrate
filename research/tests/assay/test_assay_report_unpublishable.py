# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey

import pytest

from substrate.assay_format import Verdict
from research.assay.report import build_report
from research.tests.assay.case_results import cr_verdict, floor_suite


# ── Sprint 170 (F3 fold): RUN_UNPUBLISHABLE publish-refusal branch ───────────────────────────


def test_report_unpublishable_empty_by_default_no_floor_passed():
    """Backward compat: `build_report` without `graded_rate_floor` produces an empty
    `unpublishable` tuple even when the run has NO_VERDICT cells. The old arm-completeness
    gate still fires (deltas collapse to None), but no RunUnpublishable entries surface."""
    suite = floor_suite("solver", n_cases=10)
    # solver graded 7 of 10 (3 NO_VERDICT); control graded all 10.
    results = [cr_verdict(Verdict.PASS, arm="control", case_id=f"c{i}") for i in range(10)]
    results += [cr_verdict(Verdict.PASS, arm="solver", case_id=f"c{i}") for i in range(7)]
    results += [cr_verdict(Verdict.NO_VERDICT, arm="solver", case_id=f"c{i}") for i in range(7, 10)]

    report = build_report(suite, results)
    assert report.unpublishable == ()  # no floor passed, no entries
    solver = next(a for a in report.arms if a.arm == "solver")
    # delta stays None from the pre-Sprint-170 arm-completeness gate.
    assert solver.delta_pass_k is None
    assert solver.equivalence is None


def test_report_unpublishable_names_below_floor_arm():
    """With `graded_rate_floor=0.8`, a solver with 7/10 graded (0.7) trips the branch: one
    RunUnpublishable entry names the arm; delta stays None."""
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
    """Same 7/10 graded solver against a loose floor of 0.5 — solver meets it, no
    RunUnpublishable entry surfaces, and the delta gate opens (deltas compute or return
    None from the bootstrap's own inconclusive path, but not from the floor gate)."""
    suite = floor_suite("solver", n_cases=10)
    # Mix of PASS + FAIL on both arms so the bootstrap has variance and produces a delta
    # rather than collapsing on all-pass degeneracy. Solver graded 7 of 10, floor=0.5 → meets.
    results = [cr_verdict(Verdict.PASS, arm="control", case_id=f"c{i}") for i in range(6)]
    results += [cr_verdict(Verdict.FAIL, arm="control", case_id=f"c{i}") for i in range(6, 10)]
    results += [cr_verdict(Verdict.PASS, arm="solver", case_id=f"c{i}") for i in range(4)]
    results += [cr_verdict(Verdict.FAIL, arm="solver", case_id=f"c{i}") for i in range(4, 7)]
    results += [cr_verdict(Verdict.NO_VERDICT, arm="solver", case_id=f"c{i}") for i in range(7, 10)]

    report = build_report(suite, results, graded_rate_floor=0.5)
    # Primary pin: floor met on every arm → no RunUnpublishable entries. Whether the delta
    # computes further depends on `check_control_ran`'s on-disk record check, which unit
    # tests skip; other test files (test_assay_control_plane.py) exercise the full path
    # against real records. Sprint 170's pin is: the floor gate does not add a False.
    assert report.unpublishable == ()
    solver = next(a for a in report.arms if a.arm == "solver")
    assert solver.graded_rate == pytest.approx(0.7)  # unchanged from the ArmReport population


def test_report_unpublishable_lists_every_below_floor_arm():
    """Multiple arms below the floor produce multiple RunUnpublishable entries."""
    suite = floor_suite("solver_a", "solver_b", n_cases=10)
    results = [cr_verdict(Verdict.PASS, arm="control", case_id=f"c{i}") for i in range(10)]
    # solver_a graded 5 of 10; solver_b graded 6 of 10; both below 0.8.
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
    """A control arm below the floor lands in `unpublishable` too — the report does not
    silently exempt the control from the discipline it applies to every other arm."""
    suite = floor_suite("solver", n_cases=10)
    # control graded only 6 of 10; solver graded all 10.
    results = [cr_verdict(Verdict.PASS, arm="control", case_id=f"c{i}") for i in range(6)]
    results += [
        cr_verdict(Verdict.NO_VERDICT, arm="control", case_id=f"c{i}") for i in range(6, 10)
    ]
    results += [cr_verdict(Verdict.PASS, arm="solver", case_id=f"c{i}") for i in range(10)]

    report = build_report(suite, results, graded_rate_floor=0.8)
    unpub_arms = sorted(e.arm for e in report.unpublishable)
    assert "control" in unpub_arms
    # solver's delta is None because the control fell below the floor — a delta requires
    # a valid control comparison.
    solver = next(a for a in report.arms if a.arm == "solver")
    assert solver.delta_pass_k is None


def test_report_unpublishable_reason_string_contains_the_arithmetic():
    """The reason string carries the fraction, the threshold, and the NO_VERDICT count so a
    reader without the ArmReport in front of them still sees the arithmetic."""
    suite = floor_suite("solver", n_cases=10)
    results = [cr_verdict(Verdict.PASS, arm="control", case_id=f"c{i}") for i in range(10)]
    results += [cr_verdict(Verdict.PASS, arm="solver", case_id=f"c{i}") for i in range(6)]
    results += [cr_verdict(Verdict.NO_VERDICT, arm="solver", case_id=f"c{i}") for i in range(6, 10)]

    report = build_report(suite, results, graded_rate_floor=0.8)
    entry = report.unpublishable[0]
    # 6 of 10 graded, 4 NO_VERDICT, 0.60 < 0.80 threshold.
    assert "6 of 10" in entry.reason
    assert "0.600" in entry.reason
    assert "0.800" in entry.reason
    assert "4 cells" in entry.reason
