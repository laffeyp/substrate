---
id: 1153
status: pending
phase: 5
pass_kind: functional
---

# Sprint 1153 — test coding oracle attacks by case

## scope

Give the coding oracle's four attacks one parameterized test, keeping a separate positive case and the exhausted-run check. Add corrected 238's ground-truth refusal check. Each case still runs the real grader.

## prerequisites

- 1152

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `research/tests/assay/test_assay_coding.py`, as 1152 leaves it
- `research/assay/coding.py`
- `research/assay/oracle.py`
- `example_topologies/coding_flow/gate.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Overfit, early process exit, held-out overwrite and pytest configuration injection all fail.
- Successful and failed candidates retain external-grader and non-replayable metadata assertions.
- Provenance, suite, sanitizer and rotate-left tests remain.

## artifact contract

### Files created

- none

### Files modified

- `research/tests/assay/test_assay_coding.py`

### Edits

Apply literal old/new text directly with `apply_patch`. Never parse or extract Markdown code fences to generate source. Four-backtick fences below enclose Python strings containing triple backticks; those inner backticks are literal source. Run numbered actions in order from the repository root. Stop under E4 on a mismatch or failed command.

1. Replace the block from `_PROBLEM = CodingProblem(` through the positive assertion immediately before `_CONFIGURATION`. Old:

````python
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
````

New:

````python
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
````

2. Remove this old block between the provenance test and the suite test. Its assertions now stand in step 1:

````python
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
````

3. Remove this constant between the suite and sanitizer tests:

```python
_GATE_HARD = "python -m pytest -c /dev/null -q"
```

4. Remove the old injection test between sanitizer and rotate-left tests. Its case and gate command are in step 1:

````python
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
````

5. Format before any check:

```
uv run --locked --extra dev --python 3.12 ruff format research/tests/assay/test_assay_coding.py
```

6. Run every command under Content assertions and Command exit codes, in order.

7. Commit only the source file through the normal hook:

```
git add research/tests/assay/test_assay_coding.py
git -c core.hooksPath=.githooks commit -m "pass 5, card 1153: test coding oracle attacks by case"
```

### Content assertions

The helper preserves both named files; expected exit 0:

```
uv run --locked --extra dev --python 3.12 python -c '
from example_topologies.coding_flow import parse_artifacts
from research.tests.assay.test_assay_coding import _file
assert parse_artifacts(_file("m.py", "x = 1\n") + _file("pytest.ini", "[pytest]\n")).keys() == {"m.py", "pytest.ini"}
'
```

### Command exit codes

Every command returns 0:

```
uv run --locked --extra dev --python 3.12 ruff check research/tests/assay/test_assay_coding.py
uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 research/tests/assay/test_assay_coding.py
uv run --locked --extra dev --python 3.12 pytest research/tests/assay/test_assay_coding.py
uv run --locked --extra dev --python 3.12 ruff format --check research/tests/assay/test_assay_coding.py
```

## observation contract

The four attacks and positive candidate write files and run the real subprocess gates. Exhaustion and incorrect ground truth exercise the public oracle. No gate is replaced or mocked.

## done criteria

All four attacks fail, the positive candidate passes, metadata assertions hold and the entire affected test file passes.

## notes

Rules 12 and 21: `_problem`, `_file` and `_record` serve their consumers immediately in this stage. This is corrected 238's oracle text, including both metadata assertions. The isolated fixture's id/spec follow corrected 238; its dev and grading assertions and command remain. The old test names are replaced by corresponding cases, with no behavior omitted.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] Context files cover the edits.
- [x] Emits names no new tag.
- [x] Assertions and commands require exit 0.
- [x] Observation contract is present.
- [x] One file, one concept.
