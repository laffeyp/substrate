---
id: 1154
status: pending
phase: 5
pass_kind: functional
---

# Sprint 1154 — finish coding suite and gate tests

## scope

Finish the suite, sanitizer and rotate-left tests in corrected 238's form. Keep the explicit problem-id and held-out-file assertions alongside ground-truth equality. The resulting file is corrected 238's source after formatting.

## prerequisites

- 1153

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `research/tests/assay/test_assay_coding.py`, as 1153 leaves it
- `research/assay/coding.py`
- `research/assay/coding_problems/lists.py`
- `example_topologies/coding_flow/gate.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- All four arms, control, margin, problem id and held-out file remain asserted.
- The two allowed and six denied sanitizer names remain covered.
- The rotate-left overfit still fails a real subprocess gate.
- All oracle and provenance cases from 1152–1153 remain unchanged.

## artifact contract

### Files created

- none

### Files modified

- `research/tests/assay/test_assay_coding.py`

### Edits

Apply literal replacement text directly with `apply_patch`; never parse or extract Markdown fences to generate source. Four-backtick fences contain literal triple backticks inside Python strings. Run numbered actions in order from the repository root; stop under E4 on a mismatch or failed command.

1. Replace the complete suite test. Old:

```python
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
```

New:

```python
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
```

2. Replace the complete sanitizer test. Old:

```python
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
```

New:

```python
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
```

3. Replace the final test. Old:

````python
def test_rotate_left_held_out_has_teeth():
    p = next(x for x in coding_problem_bank() if x.problem_id == "rotate_left")
    overfit = "# path: rl.py\n```python\ndef rotate_left(xs: list[int], k: int) -> list[int]:\n    return xs\n```\n"
    arts = {**parse_artifacts(overfit), **p.grading_tests}
    assert run_gate(arts, p.grading_command).passed is False
````

New:

```python
def test_rotate_left_held_out_has_teeth():
    problem = next(p for p in coding_problem_bank() if p.problem_id == "rotate_left")
    overfit = _file("rl.py", "def rotate_left(xs: list[int], k: int) -> list[int]:\n    return xs\n")

    result = run_gate(
        {**parse_artifacts(overfit), **problem.grading_tests}, problem.grading_command
    )

    assert result.passed is False
```

4. Format before any check:

```
uv run --locked --extra dev --python 3.12 ruff format research/tests/assay/test_assay_coding.py
```

5. Run every command under Content assertions and Command exit codes in order.

6. Commit only this source file through the normal hook:

```
git add research/tests/assay/test_assay_coding.py
git -c core.hooksPath=.githooks commit -m "pass 5, card 1154: finish coding suite and gate tests"
```

### Content assertions

Corrected 238's helper assertion; expected exit 0:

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
uv run --locked --extra dev --python 3.12 ruff check research/tests/assay
uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 research/tests/assay/test_assay_coding.py
uv run --locked --extra dev --python 3.12 pytest research/tests/assay/test_assay_coding.py tests/test_structure.py
uv run --locked --extra dev --python 3.12 ruff format --check research/tests/assay
```

## observation contract

The complete coding test file runs all attacks, successful grading, provenance, exhaustion, ground-truth refusal, suite fields, sanitizer and rotate-left held-out gate. The gates run real subprocesses; none is mocked or skipped.

## done criteria

All corrected 238 assertions hold. The file has corrected 238's source after formatting.

## notes

Rule 21: setup, action, result through public interfaces. Reuse the `_file` helper from 1153. The sanitizer now uses one common content string, as corrected 238 specifies; all filenames remain. No runtime behavior changes.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] Context files cover the edits.
- [x] Emits names no new tag.
- [x] Assertions and commands require exit 0.
- [x] Observation contract is present.
- [x] One file, one concept.
