# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Per-test outcomes and regression signals parsed from a `pytest -rA` run."""

from __future__ import annotations

import re

_PASSED = re.compile(r"(\d+)\s+passed")
_FAILED = re.compile(r"\d+\s+failed")
_ERRORS = re.compile(r"\d+\s+error")
_OUTCOME = re.compile(r"^(PASSED|FAILED|ERROR|SKIPPED|XFAIL|XPASS)\s+(\S+)", re.MULTILINE)


def parse_test_outcomes(output: str) -> dict[str, str]:
    return {tid: status.lower() for status, tid in _OUTCOME.findall(output)}


def passed_tests(output: str) -> set[str]:
    return {tid for tid, status in parse_test_outcomes(output).items() if status == "passed"}


def regression_passed(returncode: int, output: str) -> bool:
    if returncode != 0:
        return False
    low = output.lower()
    if _FAILED.search(low) or _ERRORS.search(low):
        return False
    m = _PASSED.search(output)
    return m is not None and int(m.group(1)) >= 1


def regression_held(
    passed_at_base: set[str], patched_output: str, in_scope_files: frozenset[str] | None = None
) -> bool:
    outcomes = parse_test_outcomes(patched_output)
    if in_scope_files is None:
        ran = [tid for tid in passed_at_base if tid in outcomes]
        return bool(ran) and all(outcomes[tid] == "passed" for tid in ran)
    in_scope = {tid for tid in passed_at_base if tid.split("::")[0] in in_scope_files}
    if not in_scope:
        return False
    return all(outcomes.get(tid) == "passed" for tid in in_scope)
