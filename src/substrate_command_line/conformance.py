# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Defines `substrate conformance`, which runs the conformance checks and reports each one."""

from __future__ import annotations

import asyncio
import sys

import click

from substrate_testing.conformance.record_checks import PERFORMANCE_FLOOR
from substrate_testing.conformance.report import run_conformance
from substrate_testing.conformance.result import CheckResult, ConformanceReport, Status

from .utils import EXIT_FAILED, EXIT_OK, console

_LABELS: dict[Status, str] = {
    Status.PASS: "PASS",
    Status.FAIL: "FAIL",
    Status.DEFERRED: "DEFERRED (spec-amended A1.1)",
    Status.SKIPPED: "SKIPPED (--no-perf; not spec-amended)",
}


def _print_result(result: CheckResult, total: int) -> None:
    click.echo(f"  [{result.number:02d}/{total}] {result.name:<32} ... {_LABELS[result.status]}")
    if result.status is not Status.PASS or result.number == PERFORMANCE_FLOOR.number:
        console.print(f"         {result.detail}")


def _print_verdict(report: ConformanceReport) -> None:
    summary = (
        f"{report.passed} passed, {report.failed} failed, "
        f"{report.deferred} deferred, {report.skipped} skipped"
    )
    if report.failed:
        click.echo(f"\n{summary}. {report.failed} FAILED — release gate not met.")
        return
    click.echo(f"\n{summary}. No check FAILED.")
    if report.deferred:
        console.print(
            f"NOTE: {report.deferred} check(s) DEFERRED (spec-amended, A1.1) — distinct "
            f"from pass; v1.0 ships with these deferred. NOT a green pass."
        )
    if report.skipped:
        console.print(
            f"NOTE: {report.skipped} check(s) SKIPPED on this invocation (e.g. --no-perf) "
            f"— run the default `substrate conformance` (no flags) to exercise them."
        )


@click.command()
@click.option("--no-perf", is_flag=True, help="skip the perf-floor probe (check 15)")
def conformance(*, no_perf: bool) -> None:
    """Run the conformance checks, the gate of a release.

    Each check passes, fails, is deferred by the spec, or is skipped on this call. A deferred
    or skipped check is not a pass. Exit: 0 no check failed, 1 one did."""
    report = asyncio.run(run_conformance(include_perf=not no_perf))
    console.print(f"Running {len(report.results)} conformance checks (product §7)...")
    for result in report.results:
        _print_result(result, len(report.results))
    _print_verdict(report)
    sys.exit(EXIT_OK if report.all_non_failing else EXIT_FAILED)
