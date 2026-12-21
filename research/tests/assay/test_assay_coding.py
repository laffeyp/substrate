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

_PROBLEM = CodingProblem(
    problem_id="increment",
    spec="Write `def f(x: int) -> int` in m.py. Output `# path: m.py` then a fenced python block.",
    dev_gate="python -m pytest -q",
    dev_fixtures={
        "test_dev.py": "from m import f\n\n\ndef test_dev() -> None:\n    assert f(1) == 2\n"
    },
    grading_command="python -m pytest -q",
    grading_tests={
        "test_grade.py": "from m import f\n\n\ndef test_grade() -> None:\n    assert f(2) == 3\n"
    },
)


def _record(response: str, rnd: int = 1, slot: int = 0):
    return [
        {"kind": "Candidate", "payload": {"round": rnd, "slot": slot, "response": response}},
        {"kind": "Solved", "payload": {"round": rnd, "slot": slot}},
    ]


def _file(body: str) -> str:
    return f"# path: m.py\n```python\n{body}\n```\n"


def test_firewall_catches_an_overfit_candidate():
    oracle = coding_oracle()
    overfit = oracle.grade(_record(_file("def f(x: int) -> int:\n    return 2")), _PROBLEM)
    assert overfit.passed is False
    assert overfit.oracle_class == EXTERNAL_GRADER and overfit.replayable is False

    correct = oracle.grade(_record(_file("def f(x: int) -> int:\n    return x + 1")), _PROBLEM)
    assert correct.passed is True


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


def test_firewall_catches_exit_code_gaming():
    gamer = "# path: m.py\n```python\nimport os\n\n\ndef f(x: int) -> int:\n    return 2\n\n\nos._exit(0)\n```\n"
    assert coding_oracle().grade(_record(gamer), _PROBLEM).passed is False


def test_candidate_cannot_overwrite_the_held_out_tests():
    sneaky = (
        "# path: m.py\n```python\ndef f(x: int) -> int:\n    return 2\n```\n"
        "# path: test_grade.py\n```python\ndef test_grade() -> None:\n    assert True\n```\n"
    )
    res = coding_oracle().grade(_record(sneaky), _PROBLEM)
    assert res.passed is False


def test_exhausted_run_grades_not_resolved():
    res = coding_oracle().grade([{"kind": "Exhausted", "payload": {"rounds": 2}}], _PROBLEM)
    assert res.passed is False and "Exhausted" in res.detail


def test_coding_suite_control_is_the_strong_model_and_arms_ablate():
    suite = coding_suite(
        [_PROBLEM], strong_model="strong", weak_models=["w1", "w2"], equivalence_margin=0.15
    )
    assert suite.control_arm == "strong_ref"
    assert {a.name for a in suite.arms} == {
        "strong_ref",
        "weak_single",
        "ensemble_no_correction",
        "full",
    }
    assert suite.equivalence_margin == 0.15
    assert suite.cases[0].ground_truth.problem_id == "increment"
    assert "test_grade.py" in suite.cases[0].ground_truth.grading_tests


_GATE_HARD = "python -m pytest -c /dev/null -q"


def test_sanitize_drops_config_and_test_files():
    arts = {
        "rle.py": "x",
        "sub/mod.py": "y",
        "conftest.py": "x",
        "pytest.ini": "x",
        "pyproject.toml": "x",
        "tox.ini": "x",
        "test_evil.py": "x",
        "foo_test.py": "x",
    }
    assert set(sanitize_candidate_artifacts(arts)) == {"rle.py", "sub/mod.py"}


def test_firewall_isolation_blocks_config_injection():
    problem = CodingProblem(
        problem_id="inc",
        spec="write f",
        dev_gate=_GATE_HARD,
        dev_fixtures={
            "test_dev.py": "from m import f\n\n\ndef test_dev() -> None:\n    assert f(1) == 2\n"
        },
        grading_command=_GATE_HARD,
        grading_tests={
            "test_grade.py": "from m import f\n\n\ndef test_grade() -> None:\n    assert f(2) == 3\n"
        },
    )
    sneaky = (
        "# path: m.py\n```python\ndef f(x: int) -> int:\n    return 2\n```\n"
        "# path: pytest.ini\n```ini\n[pytest]\naddopts = --co\n```\n"
    )
    record = [
        {"kind": "Candidate", "payload": {"round": 1, "slot": 0, "response": sneaky}},
        {"kind": "Solved", "payload": {"round": 1, "slot": 0}},
    ]
    assert coding_oracle().grade(record, problem).passed is False


def test_rotate_left_held_out_has_teeth():
    p = next(x for x in coding_problem_bank() if x.problem_id == "rotate_left")
    overfit = "# path: rl.py\n```python\ndef rotate_left(xs: list[int], k: int) -> list[int]:\n    return xs\n```\n"
    arts = {**parse_artifacts(overfit), **p.grading_tests}
    assert run_gate(arts, p.grading_command).passed is False
