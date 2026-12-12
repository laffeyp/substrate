# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The pytest -rA output parsers and regression signals: pure units."""

from research.swebench.solver.select_execution import (
    parse_test_outcomes,
    passed_tests,
    regression_held,
    regression_passed,
)

# a realistic pytest -rA summary tail: some pass, some fail (one is a pre-existing/env failure).
_RA_OUTPUT = """\
PASSED tests/test_json.py::test_dump
PASSED tests/test_json.py::test_load
FAILED tests/test_views.py::test_deprecated - DeprecationWarning
ERROR tests/test_cli.py::test_x
======= 2 passed, 1 failed, 1 error =======
"""


def test_parse_test_outcomes_and_passed() -> None:
    outcomes = parse_test_outcomes(_RA_OUTPUT)
    assert outcomes["tests/test_json.py::test_dump"] == "passed"
    assert outcomes["tests/test_views.py::test_deprecated"] == "failed"
    assert outcomes["tests/test_cli.py::test_x"] == "error"
    assert passed_tests(_RA_OUTPUT) == {
        "tests/test_json.py::test_dump",
        "tests/test_json.py::test_load",
    }


def test_regression_held_charges_only_new_failures() -> None:
    base = passed_tests(_RA_OUTPUT)  # the two test_json tests
    # patched run: a base-passing test still passes, and a test that FAILED at base still fails (env
    # noise) -> held (the pre-existing failure is not charged to the candidate).
    patched_ok = (
        "PASSED tests/test_json.py::test_dump\nFAILED tests/test_views.py::test_deprecated - x\n"
    )
    assert regression_held(base, patched_ok) is True
    # patched run where a base-PASSING test now fails -> a real regression -> not held.
    patched_bad = "FAILED tests/test_json.py::test_dump - broke\n"
    assert regression_held(base, patched_bad) is False
    # nothing from the base-passing set ran (collection broke) -> no positive evidence -> not held.
    assert regression_held(base, "ERROR tests/test_other.py::test_z\n") is False


def test_regression_held_scope_aware_vanished_test_is_charged() -> None:
    # the hole review #70 found+reproduced: a base-passing test VANISHES (patch broke its module
    # collection) while others still pass. Unscoped, the old check missed it; scope-aware, it's
    # charged.
    base = {"tests/test_json.py::test_a", "tests/test_views.py::test_b"}
    # patched: test_json reappears+passes, test_views VANISHED (its file was in scope but no line
    # emitted).
    patched = "PASSED tests/test_json.py::test_a\n1 passed\n"
    in_scope = frozenset({"tests/test_json.py", "tests/test_views.py"})
    assert (
        regression_held(base, patched, in_scope) is False
    )  # the vanished in-scope base-pass is charged
    # but a base-passing test in a file the candidate did NOT run is legitimately absent, not
    # charged.
    assert regression_held(base, patched, frozenset({"tests/test_json.py"})) is True


def test_regression_passed_requires_positive_evidence() -> None:
    assert regression_passed(0, "3 passed in 0.1s") is True
    assert regression_passed(1, "3 passed") is False  # non-zero exit
    assert regression_passed(0, "1 failed, 2 passed") is False  # a failure
    assert regression_passed(0, "1 error") is False  # an error
    assert regression_passed(0, "no tests ran") is False  # no positive evidence (exit-gaming)
