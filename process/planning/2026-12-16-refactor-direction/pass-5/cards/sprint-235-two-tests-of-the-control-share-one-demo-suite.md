---
id: 235
status: pending
phase: 5
pass_kind: functional
---

# Sprint 235 — two tests of a paired run share one demo suite

## scope

`test_assay_control_plane.py` and `test_assay_grader_error_and_qualifiers.py` hold the same Topology and the same suite of two arms. They stand once, in `demo_suite.py`. Each refusal of a suite is matched by its text, and a control whose record is damaged is tested.

## prerequisites

- 013, 014 (change the imports of both), 226 (what is read as no run), 1148 (`run_suite`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `research/tests/assay/test_assay_control_plane.py` and `test_assay_grader_error_and_qualifiers.py`, as card 014 leaves them
- `research/assay/suite.py`, `research/assay/control_check.py`
- `research/assay/oracle.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No test goes, and no assertion goes.

## artifact contract

### Files created

- `research/tests/assay/demo_suite.py`

### Files modified

- `research/tests/assay/test_assay_control_plane.py`
- `research/tests/assay/test_assay_grader_error_and_qualifiers.py`

### Edits

1. **`research/tests/assay/demo_suite.py`**, new:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""A suite of two cases and two arms without a model: one arm answers both, the control one."""

from __future__ import annotations

from msgspec import Struct

from research.assay import BASELINE, FULL, Arm, Case, LogProjectionOracle, Suite
from substrate import Initial, Producer, Topology, all_completed
from substrate_language_models.deterministic_responder import DeterministicResponder
from substrate_language_models.model_call import ModelRequest, ModelUsage


class Final(Struct, frozen=True):
    text: str


def answer_topology(answer):
    responder = DeterministicResponder(seed=0)

    async def answerer(_given):
        reply = await responder.respond(ModelRequest(prompt="decide"))
        yield reply.usage
        yield Final(text=answer)

    producer = Producer(answerer, (ModelUsage, Final), deterministic=True)
    return Topology(
        producers=(producer,),
        initial=(Initial(producer, input=None),),
        termination=all_completed(),
    )


def final_text(envelopes):
    finals = [event for event in envelopes if event["kind"] == Final.__name__]
    return finals[-1]["payload"]["text"] if finals else None


def demo_suite() -> Suite:
    return Suite(
        name="demo",
        version="0.1",
        cases=(Case("a", {}, "20"), Case("b", {}, "30")),
        arms=(
            Arm(name="baseline", role=BASELINE, build=lambda _case: answer_topology("20")),
            Arm(name="full", role=FULL, build=lambda case: answer_topology(case.ground_truth)),
        ),
        oracle=LogProjectionOracle(extract=final_text, metric="exact_match"),
        control_arm="baseline",
        primary_metric="exact_match",
        null_rule="report NULL if the primary-endpoint 95% CI crosses zero at the trial budget",
    )
```

2. **`research/tests/assay/test_assay_control_plane.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests run_suite, the control-ran check and the paired report on two deterministic arms."""

from dataclasses import replace
from pathlib import Path

import pytest

from research.assay import (
    FAIL,
    NO_CONTROL,
    PASS,
    Arm,
    Case,
    build_report,
    check_control_ran,
    exact_mcnemar_p,
    run_suite,
)
from research.tests.assay.demo_suite import answer_topology, demo_suite


async def test_run_suite_and_paired_report(tmp_path):
    suite = demo_suite()

    results = await run_suite(suite, tmp_path, trials=1)
    report = build_report(suite, results)

    assert len(results) == 4
    assert report.control_check.state == PASS
    base, full = report.arms
    assert base.pass_rate == 0.5
    assert base.delta_vs_control is None
    assert full.pass_rate == 1.0
    assert full.delta_vs_control == 0.5
    assert full.discordant_control_only == 0
    assert full.discordant_arm_only == 1
    assert full.p_value == 1.0


async def test_the_report_sums_the_usage_of_an_arm(tmp_path):
    suite = demo_suite()

    report = build_report(suite, await run_suite(suite, tmp_path))

    full = report.arms[1]
    assert full.model_calls == 2
    assert full.completion_tokens == 2
    assert full.estimated_usage is True


async def test_delta_is_gated_when_control_did_not_run(tmp_path):
    suite = demo_suite()
    results = await run_suite(suite, tmp_path, trials=1)

    report = build_report(suite, [result for result in results if result.arm != "baseline"])

    assert report.control_check.state == NO_CONTROL
    for arm in report.arms:
        assert arm.delta_vs_control is None
        assert arm.p_value is None


async def test_a_control_that_ran_on_every_case_passes(tmp_path):
    suite = demo_suite()
    results = await run_suite(suite, tmp_path, trials=1)

    assert check_control_ran(results, suite).state == PASS


async def test_a_control_that_missed_a_case_fails(tmp_path):
    suite = demo_suite()
    results = await run_suite(suite, tmp_path, trials=1)
    partial = [r for r in results if not (r.arm == "baseline" and r.case_id == "b")]

    check = check_control_ran(partial, suite)

    assert check.state == FAIL and "missing" in check.detail


async def test_a_control_that_never_ran_is_no_control(tmp_path):
    suite = demo_suite()
    results = await run_suite(suite, tmp_path, trials=1)
    others = [result for result in results if result.arm != "baseline"]

    assert check_control_ran(others, suite).state == NO_CONTROL


async def test_a_control_without_its_record_fails(tmp_path):
    suite = demo_suite()
    results = await run_suite(suite, tmp_path, trials=1)
    without_records = [replace(result, root=str(tmp_path / "absent")) for result in results]

    check = check_control_ran(without_records, suite)

    assert check.state == FAIL and "no committed record" in check.detail


async def test_a_control_with_a_damaged_record_fails(tmp_path):
    suite = demo_suite()
    results = await run_suite(suite, tmp_path, trials=1)
    damaged = Path(next(r.root for r in results if r.arm == "baseline" and r.case_id == "b"))
    (damaged / "events-000000.jsonl").write_text('{"crc":"00000000","seq":0}\n')

    check = check_control_ran(results, suite)

    assert check.state == FAIL and "['b']" in check.detail


def test_exact_mcnemar_p():
    assert exact_mcnemar_p(0, 0) == 1.0
    assert exact_mcnemar_p(5, 5) == 1.0
    assert exact_mcnemar_p(8, 0) == pytest.approx(2 / 256)
    assert exact_mcnemar_p(8, 0) < 0.01


@pytest.mark.parametrize(
    ("change", "refusal"),
    [
        ({"control_arm": "nope"}, "control_arm 'nope' is not among arms"),
        ({"cases": ()}, "at least one Case"),
        ({"arms": ()}, "at least one Arm"),
        ({"cases": (Case("a/b", {}, "x"),)}, "Case.case_id must match"),
        ({"equivalence_margin": 0.0}, "equivalence_margin must be > 0"),
        ({"pass_k": 0}, "pass_k must be >= 1"),
    ],
)
def test_a_suite_that_cannot_be_run_is_refused(change, refusal):
    with pytest.raises(ValueError, match=refusal):
        replace(demo_suite(), **change)


@pytest.mark.parametrize(
    ("name", "role", "refusal"),
    [
        ("x", "not-a-role", "Arm role must be one of"),
        ("a__b", "baseline", "Arm.name must match"),
    ],
)
def test_an_arm_that_cannot_name_its_runs_is_refused(name, role, refusal):
    with pytest.raises(ValueError, match=refusal):
        Arm(name=name, role=role, build=lambda _case: answer_topology("x"))
```

3. **`research/tests/assay/test_assay_grader_error_and_qualifiers.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests Result.grader_error_band and the ensemble and split qualifiers on each ArmReport."""

from __future__ import annotations

import pytest

from research.assay import Result, build_report, run_suite
from research.assay.oracle import EXTERNAL_GRADER
from research.tests.assay.demo_suite import demo_suite
from substrate_assays.assay_format import Verdict


def _result(**band) -> Result:
    return Result(
        verdict=Verdict.PASS,
        score=1.0,
        metric="resolved",
        oracle_class=EXTERNAL_GRADER,
        replayable=False,
        **band,
    )


def test_result_grader_error_band_defaults_none() -> None:
    assert _result().grader_error_band is None


def test_result_grader_error_band_round_trips() -> None:
    assert _result(grader_error_band=0.078).grader_error_band == pytest.approx(0.078)


def test_the_band_of_a_result_cannot_be_changed() -> None:
    result = _result(grader_error_band=0.02)

    with pytest.raises(AttributeError, match="immutable"):
        result.grader_error_band = 0.5  # type: ignore[misc]


async def test_arm_report_qualifiers_default_empty(tmp_path) -> None:
    suite = demo_suite()

    report = build_report(suite, await run_suite(suite, tmp_path, trials=1))

    assert {(arm.model_ensemble_id, arm.split_id) for arm in report.arms} == {("", "")}


async def test_arm_report_qualifiers_stamped_when_passed(tmp_path) -> None:
    suite = demo_suite()
    results = await run_suite(suite, tmp_path, trials=1)

    report = build_report(
        suite,
        results,
        model_ensemble_id="kimi-k2.6+glm-5.1+nemotron-3-super",
        split_id="swebench-lite@2026-08-08",
    )

    assert {(arm.model_ensemble_id, arm.split_id) for arm in report.arms} == {
        ("kimi-k2.6+glm-5.1+nemotron-3-super", "swebench-lite@2026-08-08")
    }
```

4. The format:

```
uv run --locked --extra dev --python 3.12 ruff format research/tests/assay
```

### Content assertions

- `sh -c 'test "$(git grep -l "def answer_topology\|def _answer_topology" -- research/tests/assay | wc -l)" -le 1'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check research/tests/assay` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 research/tests/assay/demo_suite.py research/tests/assay/test_assay_control_plane.py research/tests/assay/test_assay_grader_error_and_qualifiers.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check research/tests/assay` returns 0
- `uv run --locked --extra dev --python 3.12 pytest research/tests/assay/test_assay_control_plane.py research/tests/assay/test_assay_grader_error_and_qualifiers.py` returns 0

## observation contract

The tests run the demo suite into records and read them back.

## rules

- 12: the suite the two files held stands once.
- 21: each test asks for one behavior; a refusal is matched by what it says, where five tests took any `ValueError`.

## done criteria

Both files are free of code that builds a Topology.

## notes

The old test of a suite gave its arguments by place and in the wrong order, `"nope", "m", "n"` for the metric, the null rule and the control. Every one of its suites was therefore refused for the control `"n"` or earlier, and the test could not see it, because it took any `ValueError`. `replace` changes one thing at a time.

The demo control answers "20" to both cases, so it passes one and fails one.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One helper and the two tests that shared it, one concept.
