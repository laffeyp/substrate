---
id: 238
status: superseded
phase: 5
pass_kind: functional
---

# Sprint 238 — the coding firewall is tested attack by attack

## scope

`test_assay_coding.py` writes out four ways past the held-out tests, each with its own record. They are the cases of one test. The imports stand at the top, and the provenance test has a case for each answer.

## prerequisites

- 013, 162 (change the imports), 221 (`fingerprint`), 223 (the module it tests)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `research/tests/assay/test_assay_coding.py`, as card 162 leaves it
- `research/assay/coding.py`, as card 223 leaves it

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No test goes without its assertions.

## artifact contract

### Files created

- none

### Files modified

- `research/tests/assay/test_assay_coding.py`

### Edits

1. **`research/tests/assay/test_assay_coding.py`**, the whole file. New:

```python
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
    overfit = _file("rl.py", "def rotate_left(xs: list[int], k: int) -> list[int]:\n    return xs\n")

    result = run_gate(
        {**parse_artifacts(overfit), **problem.grading_tests}, problem.grading_command
    )

    assert result.passed is False
```

2. The format:

```
uv run --locked --extra dev --python 3.12 ruff format research/tests/assay/test_assay_coding.py
```

### Content assertions

- The helper's text is read as the files it names:

```
uv run --locked --extra dev --python 3.12 python -c '
from example_topologies.coding_flow import parse_artifacts
from research.tests.assay.test_assay_coding import _file
assert parse_artifacts(_file("m.py", "x = 1\n") + _file("pytest.ini", "[pytest]\n")).keys() == {"m.py", "pytest.ini"}
'
```

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check research/tests/assay` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 research/tests/assay/test_assay_coding.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check research/tests/assay` returns 0
- `uv run --locked --extra dev --python 3.12 pytest research/tests/assay/test_assay_coding.py` returns 0

## observation contract

Each case writes a candidate's files and runs the real gate on them in a process of its own.

## rules

- 9: every import is at the top, from the faces of the packages.
- 12: `fingerprint` makes the mark of a configuration.
- 21: each way past the firewall is a case with a name.

## done criteria

Every attack the file knew is a case of one test.

## notes

E5 correction, 2026-12-20: retain the failed candidate's external-grader and non-replayable metadata checks in the attack cases, not only in the successful case. The suite retains explicit problem-id and held-out-file assertions alongside object equality.

Where the old tests are now. `catches_an_overfit_candidate` is the first test and the first case; `catches_exit_code_gaming`, `candidate_cannot_overwrite_the_held_out_tests` and `isolation_blocks_config_injection` are the other three.

`test_coding_problems.py` was read and needs no change but the import card 162 gives it. It has one test for each problem of the bank and one for the firewall.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One file, one concept.
