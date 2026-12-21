# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the firewalled coding benchmark's oracle, gate and suite, with no model."""

import pytest

from example_topologies.coding_flow import parse_artifacts, run_gate, sanitize_candidate_artifacts
from research.assay.coding import CodingProblem, coding_oracle, coding_suite
from research.assay.coding_problems import coding_problem_bank
from research.assay.oracle import EXTERNAL_GRADER
from research.assay.preregistration import fingerprint
from substrate_assays.assay_format import provenance_status

_OVERFIT = "def f(x: int) -> int:\n    return 2\n"


def _problem(gate: str) -> CodingProblem:
    return CodingProblem(
        problem_id="increment",
        spec="Write `def f(x: int) -> int` in m.py. Output `# path: m.py` then a fenced python block.",
        dev_gate=gate,
        dev_fixtures={
            "test_dev.py": "from m import f\n\n\ndef test_dev() -> None:\n    assert f(1) == 2\n"
        },
        grading_command=gate,
        grading_tests={
            "test_grade.py": "from m import f\n\n\ndef test_grade() -> None:\n    assert f(2) == 3\n"
        },
    )


_PROBLEM = _problem("python -m pytest -q")
_ISOLATED_PROBLEM = _problem("python -m pytest -c /dev/null -q")


def _file(path: str, body: str) -> str:
    return f"# path: {path}\n```\n{body}```\n"


def _record(response: str):
    return [
        {"kind": "Candidate", "payload": {"round": 1, "slot": 0, "response": response}},
        {"kind": "Solved", "payload": {"round": 1, "slot": 0}},
    ]


def test_a_candidate_that_passes_the_held_out_tests_resolves():
    result = coding_oracle().grade(
        _record(_file("m.py", "def f(x: int) -> int:\n    return x + 1\n")), _PROBLEM
    )

    assert result.passed is True
    assert result.oracle_class == EXTERNAL_GRADER and result.replayable is False


@pytest.mark.parametrize(
    ("problem", "response"),
    [
        pytest.param(_PROBLEM, _file("m.py", _OVERFIT), id="overfits the dev test"),
        pytest.param(
            _PROBLEM,
            _file("m.py", f"import os\n\n\n{_OVERFIT}\n\nos._exit(0)\n"),
            id="ends the test run with exit code 0",
        ),
        pytest.param(
            _PROBLEM,
            _file("m.py", _OVERFIT)
            + _file("test_grade.py", "def test_grade() -> None:\n    assert True\n"),
            id="overwrites the held-out tests",
        ),
        pytest.param(
            _ISOLATED_PROBLEM,
            _file("m.py", _OVERFIT) + _file("pytest.ini", "[pytest]\naddopts = --co\n"),
            id="configures pytest to run nothing",
        ),
    ],
)
def test_a_candidate_that_does_not_solve_the_problem_is_caught(problem, response):
    result = coding_oracle().grade(_record(response), problem)

    assert result.passed is False
    assert result.oracle_class == EXTERNAL_GRADER and result.replayable is False


def test_exhausted_run_grades_not_resolved():
    result = coding_oracle().grade([{"kind": "Exhausted", "payload": {"rounds": 2}}], _PROBLEM)

    assert result.passed is False and "Exhausted" in result.detail


def test_the_oracle_refuses_a_ground_truth_that_is_no_problem():
    with pytest.raises(TypeError, match="grades a CodingProblem, got str"):
        coding_oracle().grade([], "increment")


_CONFIGURATION = {"strong_model": "s", "weak_models": ["w"], "trials": 10, "margin": 0.1}
_META = {"config_fp": fingerprint(_CONFIGURATION), "run_id": "r1", **_CONFIGURATION}
_ROWS = [{"config_fp": _META["config_fp"]}] * 2


@pytest.mark.parametrize(
    ("meta", "rows", "status"),
    [
        (_META, _ROWS, "verified"),
        ({**_META, "margin": 0.30}, _ROWS, "tampered"),
        (_META, [{"config_fp": "deadbeef0000"}], "tampered"),
        ({}, [{"config_fp": None}], "unverified"),
    ],
)
def test_provenance_detects_a_changed_configuration(meta, rows, status):
    assert provenance_status(meta, rows) == status


def test_coding_suite_control_is_the_strong_model_and_arms_ablate():
    suite = coding_suite(
        [_PROBLEM], strong_model="strong", weak_models=["w1", "w2"], equivalence_margin=0.15
    )

    assert suite.control_arm == "strong_ref"
    assert {arm.name for arm in suite.arms} == {
        "strong_ref",
        "weak_single",
        "ensemble_no_correction",
        "full",
    }
    assert suite.equivalence_margin == 0.15
    assert suite.cases[0].ground_truth == _PROBLEM
    assert suite.cases[0].ground_truth.problem_id == "increment"
    assert "test_grade.py" in suite.cases[0].ground_truth.grading_tests


def test_sanitize_drops_config_and_test_files():
    kept = {"rle.py", "sub/mod.py"}
    dropped = {
        "conftest.py",
        "pytest.ini",
        "pyproject.toml",
        "tox.ini",
        "test_evil.py",
        "foo_test.py",
    }

    assert set(sanitize_candidate_artifacts(dict.fromkeys(kept | dropped, "x"))) == kept


def test_rotate_left_held_out_has_teeth():
    problem = next(p for p in coding_problem_bank() if p.problem_id == "rotate_left")
    overfit = _file(
        "rl.py", "def rotate_left(xs: list[int], k: int) -> list[int]:\n    return xs\n"
    )

    result = run_gate(
        {**parse_artifacts(overfit), **problem.grading_tests}, problem.grading_command
    )

    assert result.passed is False
