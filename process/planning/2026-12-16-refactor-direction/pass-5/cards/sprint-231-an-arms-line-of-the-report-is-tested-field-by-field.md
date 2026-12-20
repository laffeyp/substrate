---
id: 231
status: pending
phase: 5
pass_kind: functional
---

# Sprint 231 — an arm's line of the report is tested field by field

## scope

`test_assay_report_arm_fields.py` builds the same suite six times and replaces a private function. It takes its suite, results and finished record from `case_results.py`, and each test asks for one thing. The comparison with the control gets a test of its own, on a real record.

## prerequisites

- 228 (the report), 230 (the helpers)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `research/tests/assay/test_assay_report_arm_fields.py`
- `research/tests/assay/case_results.py`, as card 230 leaves it
- `research/assay/report.py`, as card 228 leaves it

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Every assertion of the six old tests is made by a new one.

## artifact contract

### Files created

- none

### Files modified

- `research/tests/assay/test_assay_report_arm_fields.py`

### Edits

1. **`research/tests/assay/test_assay_report_arm_fields.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the report's per-arm fields: reproduction agreement, resolves per call and recall."""

from __future__ import annotations

import pytest

from research.assay.report import build_report
from research.assay.run import UsageTotals
from research.tests.assay.case_results import case_result, finished_run, reported_suite
from substrate_assays.assay_format import Verdict

PASS, FAIL = Verdict.PASS, Verdict.FAIL


def _solver_line(*results, n_cases=1):
    suite = reported_suite("solver", control="solver", n_cases=n_cases)
    (line,) = build_report(suite, results).arms
    return line


def test_an_arm_carries_its_reproduction_agreement():
    line = _solver_line(
        case_result(PASS, reproduction="resolved"), case_result(FAIL, reproduction="reproduced")
    )

    assert line.repro_2x2 == {
        "resolved_and_passed": 1,
        "resolved_and_failed": 0,
        "reproduced_and_passed": 0,
        "reproduced_and_failed": 1,
    }
    assert line.repro_kappa == pytest.approx(1.0)
    assert line.repro_agreement_rate == pytest.approx(1.0)


def test_an_arm_without_reproductions_has_no_agreement():
    line = _solver_line(case_result(PASS), case_result(FAIL))

    assert line.repro_2x2 is None
    assert line.repro_kappa is None
    assert line.repro_agreement_rate is None


async def test_each_arm_keeps_its_own_reproductions_when_two_are_compared(tmp_path):
    root = await finished_run(tmp_path / "control")
    suite = reported_suite("control", "candidate", control="control", n_cases=4)
    results = []
    for i in range(4):
        verdict = PASS if i < 2 else FAIL
        results += [
            case_result(
                verdict, arm="control", case_id=f"c{i}", reproduction="reproduced", root=root
            ),
            case_result(PASS, arm="candidate", case_id=f"c{i}", reproduction="resolved"),
        ]

    control, candidate = build_report(suite, results).arms

    assert control.delta_vs_control is None
    assert control.repro_2x2 == {
        "resolved_and_passed": 0,
        "resolved_and_failed": 0,
        "reproduced_and_passed": 2,
        "reproduced_and_failed": 2,
    }
    assert control.repro_kappa == pytest.approx(0.0)
    assert control.repro_agreement_rate == pytest.approx(0.5)
    assert candidate.delta_vs_control is not None
    assert candidate.repro_2x2 == {
        "resolved_and_passed": 4,
        "resolved_and_failed": 0,
        "reproduced_and_passed": 0,
        "reproduced_and_failed": 0,
    }
    assert candidate.repro_kappa is None
    assert candidate.repro_agreement_rate == pytest.approx(1.0)


async def test_only_the_cases_both_arms_graded_are_compared(tmp_path):
    root = await finished_run(tmp_path / "control")
    suite = reported_suite("control", "candidate", control="control", n_cases=5)
    control = [PASS, FAIL, FAIL, PASS, Verdict.NO_VERDICT]
    candidate = [FAIL, PASS, PASS, PASS, PASS]
    results = [
        case_result(verdict, arm="control", case_id=f"c{i}", root=root)
        for i, verdict in enumerate(control)
    ] + [
        case_result(verdict, arm="candidate", case_id=f"c{i}")
        for i, verdict in enumerate(candidate)
    ]

    _, line = build_report(suite, results, graded_rate_floor=0.5).arms

    assert line.discordant_control_only == 1
    assert line.discordant_arm_only == 2
    assert line.delta_vs_control == pytest.approx(1 / 4)
    assert line.p_value == pytest.approx(1.0)


def test_resolves_per_call_divides_the_passes_by_the_calls():
    metered = UsageTotals(
        prompt_tokens=100, completion_tokens=50, inference_ms=1000, model_calls=3, estimated=False
    )

    line = _solver_line(
        case_result(PASS, usage=metered), case_result(PASS, trial=1, usage=metered)
    )

    assert line.model_calls == 6
    assert line.resolve_per_call == pytest.approx(1 / 6)


def test_an_arm_that_called_no_model_has_no_resolves_per_call():
    line = _solver_line(case_result(PASS))

    assert line.model_calls == 0
    assert line.resolve_per_call is None


def test_recall_is_averaged_over_the_cells_that_carry_it():
    line = _solver_line(
        case_result(PASS, case_id="c0", recall_at_k=1.0, full_recall_at_k=True),
        case_result(PASS, case_id="c1", recall_at_k=0.5, full_recall_at_k=False),
        case_result(PASS, case_id="c2"),
        n_cases=3,
    )

    assert line.mean_recall_at_k == pytest.approx(0.75)
    assert line.full_recall_at_k_rate == pytest.approx(0.5)


def test_an_arm_whose_cells_carry_no_recall_has_none():
    line = _solver_line(case_result(PASS))

    assert line.mean_recall_at_k is None
    assert line.full_recall_at_k_rate is None


def test_the_reasons_of_ungraded_cells_are_counted():
    line = _solver_line(case_result(Verdict.NO_VERDICT, case_id="c0"), n_cases=2)

    assert line.verdict_counts == {"no_verdict": 1, "not_run": 1}
    assert line.reason_counts == {"harness_error": 1}
```

2. The format:

```
uv run --locked --extra dev --python 3.12 ruff format research/tests/assay/test_assay_report_arm_fields.py
```

### Content assertions

- `sh -c '! grep -nE "_has_committed_record|MonkeyPatch|type: ignore" research/tests/assay/test_assay_report_arm_fields.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check research/tests/assay` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 research/tests/assay/test_assay_report_arm_fields.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check research/tests/assay` returns 0
- `uv run --locked --extra dev --python 3.12 pytest research/tests/assay/test_assay_report_arm_fields.py` returns 0

## observation contract

Two tests run a Topology into a record, and the control check reads it.

## rules

- 12: the suite and the results come from `case_results.py`.
- 21: the control has a record, where a private function was replaced by its name in a string. Each test asks for one behavior.

## done criteria

The file replaces nothing of the project.

## notes

Two behaviors had no test: that only the cases both arms graded are compared, and that a cell which never ran and one without a verdict are counted apart. Both are what the report does today.

In the second, McNemar's p for 1 and 2 pairs that differ is `min(1, 2 · (1 + 3) / 8)`, which is 1.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One file, one concept.
