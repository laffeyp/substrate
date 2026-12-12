# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Per-test outcomes and regression signals parsed from a `pytest -rA` run."""

from __future__ import annotations

import re

_PASSED = re.compile(r"(\d+)\s+passed")
_FAILED = re.compile(r"\d+\s+failed")
_ERRORS = re.compile(r"\d+\s+error")
# the per-test lines pytest emits under `-rA` (the repo test_cmd already carries -rA): "PASSED
# path::test", "FAILED path::test - reason", "ERROR path::test", etc. The status is the first token,
# the id the second.
_OUTCOME = re.compile(r"^(PASSED|FAILED|ERROR|SKIPPED|XFAIL|XPASS)\s+(\S+)", re.MULTILINE)


def parse_test_outcomes(output: str) -> dict[str, str]:
    """Per-test outcomes from a `pytest -rA` run: {test_id: status_lowercased}. The grain the
    passed-at-base filter needs — a whole-run pass/fail count can't tell a NEW failure from a
    PRE-EXISTING one."""
    return {tid: status.lower() for status, tid in _OUTCOME.findall(output)}


def passed_tests(output: str) -> set[str]:
    """The test ids that PASSED in a `pytest -rA` run (the base-passing set is computed from
    this)."""
    return {tid for tid, status in parse_test_outcomes(output).items() if status == "passed"}


def regression_passed(returncode: int, output: str) -> bool:
    """The repo-derived regression set passed: exit 0 AND positive evidence (>= 1 passed, no
    failed/error). The same positive-evidence discipline as the held-out grade — a clean exit alone
    is forgeable (a patch that breaks collection can exit non-zero, or an `os._exit(0)` can exit
    clean with nothing run).

    NOTE: this whole-run bool is only honest when EVERY test passes at base. On repos that don't
    (flask runs warnings-as-errors and the pinned env emits deprecations -> ~133 unrelated base
    failures, proven by the real-runner smoke #69), use `regression_held` against a passed-at-base
    set instead — a pre-existing failure must not be charged to the candidate."""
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
    """The firewall-clean regression signal when the repo has pre-existing base failures: every
    base-passing test the candidate RAN must REAPPEAR and pass. A test failing in BOTH runs
    (env/deprecation noise) is not charged; only a base-pass -> patched-non-pass (a flip-to-fail OR
    a VANISH — the patch broke that test's module collection so it silently dropped, #70) is a
    regression.

    `in_scope_files` (the candidate's regression test files) makes the VANISH check correct under
    per-candidate proximity: a base-passing test whose file the candidate RAN but that's absent from
    the output regressed; a base-passing test in a file the candidate DIDN'T run is legitimately
    absent, not charged. None -> unscoped (static command, tests): only flip-to-fail among tests
    that reappeared is checked. Requires positive evidence: at least one in-scope base-passing test
    exists (a patch that runs nothing can't vacuously 'hold')."""
    outcomes = parse_test_outcomes(patched_output)
    if in_scope_files is None:
        ran = [tid for tid in passed_at_base if tid in outcomes]
        return bool(ran) and all(outcomes[tid] == "passed" for tid in ran)
    in_scope = {tid for tid in passed_at_base if tid.split("::")[0] in in_scope_files}
    if not in_scope:
        return False  # the candidate ran none of the base-passing tests -> no evidence
    return all(outcomes.get(tid) == "passed" for tid in in_scope)
