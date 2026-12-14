# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Conformance-harness tests (product §7; the v1.0 release-gate spine).

Asserts the harness itself: the per-check three-state status (PASS/FAIL/DEFERRED), that
check 6 is a GENUINE third state (not a green pass), and the report semantics. Runs with the
perf probe OFF (check 15 has its own dedicated benchmark + an honest open-floor status), so
this stays green and fast while never hiding the deferred/perf truth."""

import pytest

from substrate.conformance.report import run_conformance
from substrate.conformance.result import Status


@pytest.mark.timeout(60)
async def test_all_checks_run_and_none_fail_except_perf():
    report = await run_conformance(include_perf=False)
    assert len(report.results) == 17
    assert report.failed == 0, [r for r in report.results if r.status is Status.FAIL]
    assert all(r.status in (Status.PASS, Status.DEFERRED, Status.SKIPPED) for r in report.results)


@pytest.mark.timeout(60)
async def test_check_6_is_deferred_not_pass():
    report = await run_conformance(include_perf=False)
    c6 = next(r for r in report.results if r.number == 6)
    assert c6.status is Status.DEFERRED
    assert c6.status is not Status.PASS
    assert "Level 2 PASSED" in c6.detail
    assert "3(b)" in c6.detail or "3b" in c6.detail.lower()


@pytest.mark.timeout(60)
async def test_check_6_fails_on_a_level2_mismatch_not_masked_as_deferred():
    import substrate.conformance.run_checks as conf
    from substrate.record.replay import HashMismatch, ReplayResult

    real_replay = conf.replay

    def fake_replay(record, level="1"):
        if level == "2":
            return ReplayResult(
                level="2",
                frame_count=1,
                counts={},
                complete=True,
                decisions_verified=1,
                mismatches=(
                    HashMismatch(seq=3, trigger_id="t", recorded="sha256:a", recomputed="sha256:b"),
                ),
            )
        return real_replay(record, level=level)

    conf.replay = fake_replay
    try:
        import tempfile
        from pathlib import Path

        with tempfile.TemporaryDirectory() as d:
            result = await conf.check_6_replay_roundtrip(Path(d) / "r")
        assert result.status is Status.FAIL
        assert "Level 2" in result.detail
    finally:
        conf.replay = real_replay


@pytest.mark.timeout(60)
async def test_check_15_skip_is_skipped_not_deferred():
    report = await run_conformance(include_perf=False)
    c15 = next(r for r in report.results if r.number == 15)
    assert c15.status is Status.SKIPPED
    assert c15.status is not Status.DEFERRED


@pytest.mark.timeout(60)
async def test_all_non_failing_is_true_when_only_deferrals_remain():
    report = await run_conformance(include_perf=False)
    assert report.all_non_failing is True
    assert report.deferred >= 1
    assert report.skipped == 1
    assert report.passed + report.failed + report.deferred + report.skipped == 17


@pytest.mark.timeout(120)
async def test_perf_check_reports_a_real_measured_rate():
    report = await run_conformance(include_perf=True)
    c15 = next(r for r in report.results if r.number == 15)
    assert c15.status in (Status.PASS, Status.FAIL)
    assert "appends/sec" in c15.detail
