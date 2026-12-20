---
id: 233
status: pending
phase: 5
pass_kind: functional
---

# Sprint 233 — the floor of a report is tested by how many cells were graded

## scope

`test_assay_report_unpublishable.py` writes the results of each arm out as two or three lists. One helper makes them from counts, and the tests use it. The three old functions of `case_results.py` go, because nothing calls them any more.

## prerequisites

- 228 (the report), 230 (the helpers), 231, 232 (the last other users of the old functions)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `research/tests/assay/test_assay_report_unpublishable.py`
- `research/tests/assay/case_results.py`, as card 230 leaves it

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No test goes, and no assertion goes.

## artifact contract

### Files created

- none

### Files modified

- `research/tests/assay/test_assay_report_unpublishable.py`
- `research/tests/assay/case_results.py`

### Edits

1. **`research/tests/assay/test_assay_report_unpublishable.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that the report names each arm whose graded rate falls below the pre-registered floor."""

import pytest

from research.assay.report import build_report
from research.tests.assay.case_results import case_result, finished_run, reported_suite
from substrate_assays.assay_format import Verdict

N_CASES = 10


def _cells(arm, *, passed, failed=0, root=""):
    verdicts = [Verdict.PASS] * passed + [Verdict.FAIL] * failed
    verdicts += [Verdict.NO_VERDICT] * (N_CASES - len(verdicts))
    return [
        case_result(verdict, arm=arm, case_id=f"c{i}", root=root)
        for i, verdict in enumerate(verdicts)
    ]


def _report(*cells, arms=("solver",), floor=None):
    suite = reported_suite("control", *arms, control="control", n_cases=N_CASES)
    results = [result for arm_cells in cells for result in arm_cells]
    return build_report(suite, results, graded_rate_floor=floor)


def _line(report, arm):
    return next(line for line in report.arms if line.arm == arm)


def test_without_a_floor_no_arm_is_named():
    report = _report(_cells("control", passed=10), _cells("solver", passed=7))

    assert report.unpublishable == ()


@pytest.mark.parametrize("floor", [None, 0.8])
async def test_an_arm_below_the_floor_is_not_compared(tmp_path, floor):
    root = await finished_run(tmp_path / "control")

    report = _report(
        _cells("control", passed=10, root=root), _cells("solver", passed=7), floor=floor
    )

    assert _line(report, "solver").delta_pass_k is None
    assert _line(report, "solver").equivalence is None


async def test_no_arm_is_compared_with_a_control_below_the_floor(tmp_path):
    root = await finished_run(tmp_path / "control")

    report = _report(
        _cells("control", passed=6, root=root), _cells("solver", passed=10), floor=0.8
    )

    assert _line(report, "solver").delta_pass_k is None


async def test_an_arm_above_the_floor_is_compared(tmp_path):
    root = await finished_run(tmp_path / "control")

    report = _report(
        _cells("control", passed=10, root=root), _cells("solver", passed=9), floor=0.8
    )

    assert _line(report, "solver").delta_pass_k is not None


def test_an_arm_below_the_floor_is_named_with_its_rate():
    report = _report(_cells("control", passed=10), _cells("solver", passed=7), floor=0.8)

    (entry,) = report.unpublishable
    assert entry.arm == "solver"
    assert entry.graded_rate == pytest.approx(0.7)
    assert entry.threshold == pytest.approx(0.8)


def test_no_arm_is_named_when_each_meets_the_floor():
    report = _report(
        _cells("control", passed=6, failed=4), _cells("solver", passed=4, failed=3), floor=0.5
    )

    assert report.unpublishable == ()
    assert _line(report, "solver").graded_rate == pytest.approx(0.7)


def test_every_arm_below_the_floor_is_named():
    report = _report(
        _cells("control", passed=10),
        _cells("solver_a", passed=5),
        _cells("solver_b", passed=6),
        arms=("solver_a", "solver_b"),
        floor=0.8,
    )

    assert [entry.arm for entry in report.unpublishable] == ["solver_a", "solver_b"]
    assert all(entry.threshold == 0.8 and entry.graded_rate < 0.8 for entry in report.unpublishable)


def test_a_control_below_the_floor_is_named():
    report = _report(_cells("control", passed=6), _cells("solver", passed=10), floor=0.8)

    assert [entry.arm for entry in report.unpublishable] == ["control"]


def test_a_floor_given_as_a_whole_number_is_reported_as_a_float():
    report = _report(_cells("control", passed=10), _cells("solver", passed=5), floor=1)

    (entry,) = report.unpublishable
    assert isinstance(entry.threshold, float)
    assert "below pre-registered floor 1.000" in entry.reason


def test_the_reason_gives_the_numbers():
    report = _report(_cells("control", passed=10), _cells("solver", passed=6), floor=0.8)

    assert report.unpublishable[0].reason == (
        "graded 6 of 10 attempted cells (0.600) below pre-registered floor 0.800 — "
        "4 cells carried NO_VERDICT; run is not confirmatory."
    )
```

2. **`research/tests/assay/case_results.py`**. The functions `cr`, `cr_verdict` and `floor_suite` go, whole. They are:

```python
def cr(passed: bool, repro: str, arm: str = "solver", case_id: str = "c0") -> CaseResult:
    return CaseResult(
        arm=arm,
        role=FULL,
        case_id=case_id,
        trial=0,
        result=Result(
            verdict=Verdict.PASS if passed else Verdict.FAIL,
            score=1.0 if passed else 0.0,
            metric="resolved",
            oracle_class=EXTERNAL_GRADER,
            replayable=False,
        ),
        usage=UsageTotals(0, 0, 0, 0, False),
        elapsed_ms=0,
        root="",
        reproduction=repro,
    )


def cr_verdict(
    verdict: Verdict, arm: str = "solver", case_id: str = "c0", trial: int = 0
) -> CaseResult:
    return CaseResult(
        arm=arm,
        role=FULL,
        case_id=case_id,
        trial=trial,
        result=Result(
            verdict=verdict,
            score=1.0 if verdict is Verdict.PASS else 0.0,
            metric="resolved",
            oracle_class=EXTERNAL_GRADER,
            replayable=False,
        ),
        usage=UsageTotals(0, 0, 0, 0, False),
        elapsed_ms=0,
        root="",
        reproduction="",
    )


def floor_suite(*arm_names: str, control: str = "control", n_cases: int = 10) -> Suite:
    arms = tuple(
        Arm(name=name, role=FULL, build=lambda _c: None)  # type: ignore[arg-type,return-value]
        for name in (control, *arm_names)
    )
    cases = tuple(Case(case_id=f"c{i}", payload={}, ground_truth=None) for i in range(n_cases))
    return Suite(
        name="s",
        version="0.1",
        cases=cases,
        arms=arms,
        oracle=type("O", (), {"grade": lambda self, _r, _g: None})(),
        control_arm=control,
        primary_metric="resolved",
        null_rule="",
    )
```

3. The format:

```
uv run --locked --extra dev --python 3.12 ruff format research/tests/assay/case_results.py research/tests/assay/test_assay_report_unpublishable.py
```

### Content assertions

- `sh -c '! git grep -nwE "cr|cr_verdict|floor_suite" -- research/tests/assay ":(exclude)research/tests/assay/test_assay_cells.py"'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check research/tests/assay` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 research/tests/assay/case_results.py research/tests/assay/test_assay_report_unpublishable.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check research/tests/assay` returns 0
- `uv run --locked --extra dev --python 3.12 pytest research/tests/assay/test_assay_report_unpublishable.py research/tests/assay/test_assay_report_arm_fields.py research/tests/assay/test_assay_report_reproduction.py` returns 0

## observation contract

Four tests run a Topology into the record of the control.

## rules

- 12: one helper makes the cells of an arm from counts.
- 21: each test asks for one thing, and a control that is compared has a record.

## done criteria

A report below its floor is tested with a control that ran, so the floor alone keeps the delta out.

## notes

The old tests asked that an arm below the floor has no delta, but gave the control no record, so no arm would have had one at any floor. The control has a record now, and a test shows that an arm above the floor is compared.

The whole text of the reason is asked for, where five tests asked for six pieces of it.

In `test_assay_cells.py`, `cr` is the name of a variable.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept.
