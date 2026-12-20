# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the verdicts a conformance check gives, and the totals of a report."""

import pytest

from substrate_testing.conformance.result import Check, CheckResult, ConformanceReport, Status

_LOCKING = Check(10, "Persistent-bus locking")


@pytest.mark.parametrize(
    ("verdict", "status"),
    [
        (_LOCKING.passed, Status.PASS),
        (_LOCKING.failed, Status.FAIL),
        (_LOCKING.deferred, Status.DEFERRED),
        (_LOCKING.skipped, Status.SKIPPED),
    ],
)
def test_a_verdict_bears_the_number_and_the_name_of_its_check(verdict, status):
    assert verdict("why") == CheckResult(10, "Persistent-bus locking", status, "why")


def test_a_report_counts_each_status():
    report = ConformanceReport(
        (_LOCKING.passed(""), _LOCKING.passed(""), _LOCKING.deferred(""), _LOCKING.skipped(""))
    )

    totals = (report.passed, report.failed, report.deferred, report.skipped)
    assert totals == (2, 0, 1, 1)


def test_only_a_failed_check_makes_a_report_fail():
    without_failure = ConformanceReport((_LOCKING.deferred(""), _LOCKING.skipped("")))
    with_failure = ConformanceReport((_LOCKING.passed(""), _LOCKING.failed("")))

    assert without_failure.all_non_failing
    assert not with_failure.all_non_failing
