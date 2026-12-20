# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the conformance suite: the status of its checks, a replay mismatch, and its totals."""

import asyncio

import pytest

from substrate.record.replay import HashMismatch, ReplayResult
from substrate_testing.conformance import run_checks, run_conformance
from substrate_testing.conformance.result import Status

pytestmark = pytest.mark.timeout(60)


@pytest.fixture(scope="module")
def report():
    return asyncio.run(run_conformance(include_perf=False))


def _result(report, number):
    return next(result for result in report.results if result.number == number)


def test_the_seventeen_checks_run_in_order_and_none_fails(report):
    assert [result.number for result in report.results] == list(range(1, 18))
    assert [result for result in report.results if result.status is Status.FAIL] == []


def test_the_replay_of_bytes_is_deferred_and_level_2_is_said_to_pass(report):
    replay_check = _result(report, 6)

    assert replay_check.status is Status.DEFERRED
    assert "Level 2 PASSED" in replay_check.detail
    assert "Level 3(b)" in replay_check.detail


def test_the_probe_that_is_left_out_is_skipped_and_not_deferred(report):
    assert _result(report, 15).status is Status.SKIPPED


def test_a_report_without_a_failure_counts_what_is_no_pass(report):
    assert report.all_non_failing
    assert (report.passed, report.failed, report.deferred, report.skipped) == (15, 0, 1, 1)


async def test_a_mismatch_at_level_2_is_a_failure_and_not_a_deferral(tmp_path, monkeypatch):
    mismatch = HashMismatch(seq=3, trigger_id="t", recorded="sha256:a", recomputed="sha256:b")
    mismatched = ReplayResult(
        level="2",
        frame_count=1,
        counts={},
        complete=True,
        decisions_verified=1,
        mismatches=(mismatch,),
    )
    monkeypatch.setattr(run_checks, "replay", lambda record, level: mismatched)

    result = await run_checks.check_6_replay_roundtrip(tmp_path / "record")

    assert result.status is Status.FAIL
    assert "Level 2" in result.detail
    assert "first at seq 3" in result.detail


@pytest.mark.timeout(120)
async def test_the_probe_reports_the_rate_it_measured():
    measured = _result(await run_conformance(include_perf=True), 15)

    assert measured.status in (Status.PASS, Status.FAIL)
    assert "appends/sec" in measured.detail
