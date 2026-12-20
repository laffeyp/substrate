# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests what `substrate conformance` prints for a check that passes, waits, is skipped or fails."""

from click.testing import CliRunner

from substrate_command_line import main
from substrate_command_line.utils import EXIT_FAILED, EXIT_OK


def test_a_deferred_and_a_skipped_check_are_told_from_a_pass() -> None:
    result = CliRunner().invoke(main, ["conformance", "--no-perf"])

    lines = [line.strip() for line in result.stdout.splitlines()]
    assert result.exit_code == EXIT_OK, result.output
    assert len([line for line in lines if line.endswith("... PASS")]) == 15
    assert "[06/17] Replay round-trip                ... DEFERRED (spec-amended A1.1)" in lines
    assert (
        "[15/17] Performance floor (N-PERF-1)     ... SKIPPED (--no-perf; not spec-amended)"
        in lines
    )
    assert lines[-1] == "15 passed, 0 failed, 1 deferred, 1 skipped. No check FAILED."
    assert "1 check(s) DEFERRED" in result.stderr
    assert "1 check(s) SKIPPED" in result.stderr


def test_the_measured_rate_is_printed_whether_or_not_it_meets_the_floor() -> None:
    result = CliRunner().invoke(main, ["conformance"])

    assert "appends/sec" in result.stderr
    assert result.exit_code in (EXIT_OK, EXIT_FAILED)
