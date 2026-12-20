# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests run_suite, the control-ran check and the paired report on two deterministic arms."""

from dataclasses import replace
from pathlib import Path

import pytest

from research.assay import (
    FAIL,
    NO_CONTROL,
    PASS,
    Arm,
    Case,
    build_report,
    check_control_ran,
    exact_mcnemar_p,
    run_suite,
)
from research.tests.assay.demo_suite import answer_topology, demo_suite


async def test_run_suite_and_paired_report(tmp_path):
    suite = demo_suite()

    results = await run_suite(suite, tmp_path, trials=1)
    report = build_report(suite, results)

    assert len(results) == 4
    assert report.control_check.state == PASS
    base, full = report.arms
    assert base.pass_rate == 0.5
    assert base.delta_vs_control is None
    assert full.pass_rate == 1.0
    assert full.delta_vs_control == 0.5
    assert full.discordant_control_only == 0
    assert full.discordant_arm_only == 1
    assert full.p_value == 1.0


async def test_the_report_sums_the_usage_of_an_arm(tmp_path):
    suite = demo_suite()

    report = build_report(suite, await run_suite(suite, tmp_path))

    full = report.arms[1]
    assert full.model_calls == 2
    assert full.completion_tokens == 2
    assert full.estimated_usage is True


async def test_delta_is_gated_when_control_did_not_run(tmp_path):
    suite = demo_suite()
    results = await run_suite(suite, tmp_path, trials=1)

    report = build_report(suite, [result for result in results if result.arm != "baseline"])

    assert report.control_check.state == NO_CONTROL
    for arm in report.arms:
        assert arm.delta_vs_control is None
        assert arm.p_value is None


async def test_a_control_that_ran_on_every_case_passes(tmp_path):
    suite = demo_suite()
    results = await run_suite(suite, tmp_path, trials=1)

    assert check_control_ran(results, suite).state == PASS


async def test_a_control_that_missed_a_case_fails(tmp_path):
    suite = demo_suite()
    results = await run_suite(suite, tmp_path, trials=1)
    partial = [r for r in results if not (r.arm == "baseline" and r.case_id == "b")]

    check = check_control_ran(partial, suite)

    assert check.state == FAIL and "missing" in check.detail


async def test_a_control_that_never_ran_is_no_control(tmp_path):
    suite = demo_suite()
    results = await run_suite(suite, tmp_path, trials=1)
    others = [result for result in results if result.arm != "baseline"]

    assert check_control_ran(others, suite).state == NO_CONTROL


async def test_a_control_without_its_record_fails(tmp_path):
    suite = demo_suite()
    results = await run_suite(suite, tmp_path, trials=1)
    without_records = [replace(result, root=str(tmp_path / "absent")) for result in results]

    check = check_control_ran(without_records, suite)

    assert check.state == FAIL and "no committed record" in check.detail


async def test_a_control_with_a_damaged_record_fails(tmp_path):
    suite = demo_suite()
    results = await run_suite(suite, tmp_path, trials=1)
    damaged = Path(next(r.root for r in results if r.arm == "baseline" and r.case_id == "b"))
    (damaged / "events-000000.jsonl").write_text('{"crc":"00000000","seq":0}\n')

    check = check_control_ran(results, suite)

    assert check.state == FAIL and "['b']" in check.detail


def test_exact_mcnemar_p():
    assert exact_mcnemar_p(0, 0) == 1.0
    assert exact_mcnemar_p(5, 5) == 1.0
    assert exact_mcnemar_p(8, 0) == pytest.approx(2 / 256)
    assert exact_mcnemar_p(8, 0) < 0.01


@pytest.mark.parametrize(
    ("change", "refusal"),
    [
        ({"control_arm": "nope"}, "control_arm 'nope' is not among arms"),
        ({"cases": ()}, "at least one Case"),
        ({"arms": ()}, "at least one Arm"),
        ({"cases": (Case("a/b", {}, "x"),)}, "Case.case_id must match"),
        ({"equivalence_margin": 0.0}, "equivalence_margin must be > 0"),
        ({"pass_k": 0}, "pass_k must be >= 1"),
    ],
)
def test_a_suite_that_cannot_be_run_is_refused(change, refusal):
    with pytest.raises(ValueError, match=refusal):
        replace(demo_suite(), **change)


@pytest.mark.parametrize(
    ("name", "role", "refusal"),
    [
        ("x", "not-a-role", "Arm role must be one of"),
        ("a__b", "baseline", "Arm.name must match"),
    ],
)
def test_an_arm_that_cannot_name_its_runs_is_refused(name, role, refusal):
    with pytest.raises(ValueError, match=refusal):
        Arm(name=name, role=role, build=lambda _case: answer_topology("x"))
