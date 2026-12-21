# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that the report names each arm whose graded rate falls below the pre-registered floor."""

import pytest

from research.assay.report import build_report
from research.tests.assay.case_results import case_result, finished_run, reported_suite
from substrate_assays.assay_format import Verdict

N_CASES = 10


def _cells(arm, *, passed, failed=0, root=""):
    verdicts = [Verdict.PASS] * passed + [Verdict.FAIL] * failed
    verdicts += [Verdict.NO_VERDICT] * (N_CASES - len(verdicts))
    return [
        case_result(verdict, arm=arm, case_id=f"c{i}", root=root)
        for i, verdict in enumerate(verdicts)
    ]


def _report(*cells, arms=("solver",), floor=None):
    suite = reported_suite("control", *arms, control="control", n_cases=N_CASES)
    results = [result for arm_cells in cells for result in arm_cells]
    return build_report(suite, results, graded_rate_floor=floor)


def _line(report, arm):
    return next(line for line in report.arms if line.arm == arm)


def test_without_a_floor_no_arm_is_named():
    report = _report(_cells("control", passed=10), _cells("solver", passed=7))

    assert report.unpublishable == ()


@pytest.mark.parametrize("floor", [None, 0.8])
async def test_an_arm_below_the_floor_is_not_compared(tmp_path, floor):
    root = await finished_run(tmp_path / "control")

    report = _report(
        _cells("control", passed=10, root=root), _cells("solver", passed=7), floor=floor
    )

    assert _line(report, "solver").delta_pass_k is None
    assert _line(report, "solver").equivalence is None


async def test_no_arm_is_compared_with_a_control_below_the_floor(tmp_path):
    root = await finished_run(tmp_path / "control")

    report = _report(_cells("control", passed=6, root=root), _cells("solver", passed=10), floor=0.8)

    assert _line(report, "solver").delta_pass_k is None


async def test_an_arm_above_the_floor_is_compared(tmp_path):
    root = await finished_run(tmp_path / "control")

    report = _report(_cells("control", passed=10, root=root), _cells("solver", passed=9), floor=0.8)

    assert _line(report, "solver").delta_pass_k is not None


def test_an_arm_below_the_floor_is_named_with_its_rate():
    report = _report(_cells("control", passed=10), _cells("solver", passed=7), floor=0.8)

    (entry,) = report.unpublishable
    assert entry.arm == "solver"
    assert entry.graded_rate == pytest.approx(0.7)
    assert entry.threshold == pytest.approx(0.8)


def test_no_arm_is_named_when_each_meets_the_floor():
    report = _report(
        _cells("control", passed=6, failed=4), _cells("solver", passed=4, failed=3), floor=0.5
    )

    assert report.unpublishable == ()
    assert _line(report, "solver").graded_rate == pytest.approx(0.7)


def test_every_arm_below_the_floor_is_named():
    report = _report(
        _cells("control", passed=10),
        _cells("solver_a", passed=5),
        _cells("solver_b", passed=6),
        arms=("solver_a", "solver_b"),
        floor=0.8,
    )

    assert [entry.arm for entry in report.unpublishable] == ["solver_a", "solver_b"]
    assert all(entry.threshold == 0.8 and entry.graded_rate < 0.8 for entry in report.unpublishable)


def test_a_control_below_the_floor_is_named():
    report = _report(_cells("control", passed=6), _cells("solver", passed=10), floor=0.8)

    assert [entry.arm for entry in report.unpublishable] == ["control"]


def test_a_floor_given_as_a_whole_number_is_reported_as_a_float():
    report = _report(_cells("control", passed=10), _cells("solver", passed=5), floor=1)

    (entry,) = report.unpublishable
    assert isinstance(entry.threshold, float)
    assert "below pre-registered floor 1.000" in entry.reason


def test_the_reason_gives_the_numbers():
    report = _report(_cells("control", passed=10), _cells("solver", passed=6), floor=0.8)

    assert report.unpublishable[0].reason == (
        "graded 6 of 10 attempted cells (0.600) below pre-registered floor 0.800 — "
        "4 cells carried NO_VERDICT; run is not confirmatory."
    )
