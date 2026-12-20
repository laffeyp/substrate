---
id: 232
status: pending
phase: 5
pass_kind: functional
---

# Sprint 232 — the agreement of a reproduction is tested by its table

## scope

`test_assay_report_reproduction.py` gives each table as four counts and reads the answer by the names of its fields. What a record says of the selected slot is three tests, where it was one.

## prerequisites

- 1148 (`project_reproduction_for_selected`), 228 (`ReproductionAgreement`), 230 (the helpers)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `research/tests/assay/test_assay_report_reproduction.py`
- `research/tests/assay/case_results.py`, as card 230 leaves it
- `research/assay/arm_measures.py`, as card 228 leaves it

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Every assertion of the old tests is made by a new one, but for the one named in the notes, which stands twice today.

## artifact contract

### Files created

- none

### Files modified

- `research/tests/assay/test_assay_report_reproduction.py`

### Edits

1. **`research/tests/assay/test_assay_report_reproduction.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the reproduction-against-oracle 2x2 table, agreement rate and Cohen's kappa per arm."""

from __future__ import annotations

import pytest

from research.assay.arm_measures import ReproductionAgreement, repro_aggregate
from research.assay.run import project_reproduction_for_selected
from research.tests.assay.case_results import case_result
from substrate_assays.assay_format import Verdict

NO_AGREEMENT = ReproductionAgreement(table=None, kappa=None, rate=None)


def _results(resolved_passed, resolved_failed, reproduced_passed, reproduced_failed):
    return (
        [case_result(Verdict.PASS, reproduction="resolved")] * resolved_passed
        + [case_result(Verdict.FAIL, reproduction="resolved")] * resolved_failed
        + [case_result(Verdict.PASS, reproduction="reproduced")] * reproduced_passed
        + [case_result(Verdict.FAIL, reproduction="reproduced")] * reproduced_failed
    )


@pytest.mark.parametrize(
    ("counts", "rate", "kappa"),
    [
        pytest.param((3, 0, 0, 2), 1.0, 1.0, id="full agreement"),
        pytest.param((0, 2, 2, 0), 0.0, -1.0, id="full disagreement"),
        pytest.param((4, 1, 1, 4), 0.8, 0.6, id="moderate agreement"),
        pytest.param((8, 2, 0, 0), 0.8, 0.0, id="a reproduction that always resolves"),
    ],
)
def test_agreement_is_corrected_for_chance(counts, rate, kappa):
    agreement = repro_aggregate(_results(*counts))

    assert tuple(agreement.table.values()) == counts
    assert agreement.table == {
        "resolved_and_passed": counts[0],
        "resolved_and_failed": counts[1],
        "reproduced_and_passed": counts[2],
        "reproduced_and_failed": counts[3],
    }
    assert agreement.rate == pytest.approx(rate)
    assert agreement.kappa == pytest.approx(kappa)


def test_the_table_names_its_four_cells():
    agreement = repro_aggregate(_results(4, 3, 2, 1))

    assert agreement.table == {
        "resolved_and_passed": 4,
        "resolved_and_failed": 3,
        "reproduced_and_passed": 2,
        "reproduced_and_failed": 1,
    }


def test_kappa_is_undefined_when_every_cell_is_the_same():
    agreement = repro_aggregate(_results(5, 0, 0, 0))

    assert agreement.table == {
        "resolved_and_passed": 5,
        "resolved_and_failed": 0,
        "reproduced_and_passed": 0,
        "reproduced_and_failed": 0,
    }
    assert agreement.rate == pytest.approx(1.0)
    assert agreement.kappa is None


def test_other_outcomes_are_left_out_of_the_table():
    other = case_result(Verdict.PASS, reproduction="other")

    agreement = repro_aggregate([*_results(0, 0, 0, 2), other])

    assert agreement.table is not None
    assert sum(agreement.table.values()) == 2


@pytest.mark.parametrize(
    "outcomes",
    [
        (),
        ((Verdict.PASS, "other"), (Verdict.FAIL, ""), (Verdict.PASS, "")),
        ((Verdict.PASS, "RESOLVED"), (Verdict.FAIL, "Reproduced")),
    ],
)
def test_there_is_no_agreement_without_a_known_outcome(outcomes):
    results = [case_result(verdict, reproduction=outcome) for verdict, outcome in outcomes]

    assert repro_aggregate(results) == NO_AGREEMENT


def _selected(slot):
    return {
        "kind": "SelectedPatch",
        "payload": {"slot": slot, "model_patch": "diff...", "reason": "regression"},
    }


def _tested(slot, reproduction):
    return {
        "kind": "TestResults",
        "payload": {
            "slot": slot,
            "regression_passed": True,
            "reproduction": reproduction,
            "summary": "",
        },
    }


def test_the_reproduction_of_a_record_is_that_of_the_selected_slot():
    record = [_selected(1), _tested(0, "reproduced"), _tested(1, "resolved")]

    assert project_reproduction_for_selected(record) == "resolved"


def test_the_last_test_of_the_selected_slot_counts():
    record = [_selected(0), _tested(0, "reproduced"), _tested(0, "resolved")]

    assert project_reproduction_for_selected(record) == "resolved"


@pytest.mark.parametrize("record", [[], [_selected(3), _tested(0, "other")]])
def test_a_record_without_a_test_of_the_selected_slot_says_nothing(record):
    assert project_reproduction_for_selected(record) == ""
```

2. The format:

```
uv run --locked --extra dev --python 3.12 ruff format research/tests/assay/test_assay_report_reproduction.py
```

### Content assertions

- `sh -c '! grep -nE "^ +(import|from) " research/tests/assay/test_assay_report_reproduction.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check research/tests/assay` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 research/tests/assay/test_assay_report_reproduction.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check research/tests/assay` returns 0
- `uv run --locked --extra dev --python 3.12 pytest research/tests/assay/test_assay_report_reproduction.py` returns 0

## observation contract

None; the functions take values and give values.

## rules

- 9: every import is at the top.
- 21: each test is named for one behavior, and the rows of a table are cases.

## done criteria

Each behavior of the table and of the projection has one test.

## notes

E5 correction, 2026-12-20: retain the complete four-cell table for the collapsed-margin case and named table entries for every parametrized agreement case. The excluded-outcome test retains its non-None table check; no-agreement inputs retain their original passing/failing combinations, including both empty-text results. The only removed assertion remains the duplicate McNemar assertion described below.

Where the old tests are now. Perfect, trivially passing, all-disagreeing and moderate agreement are the four cases of the first test. `excludes_non_canonical_case_as_drift`, `returns_none_on_all_other_or_empty` and `returns_none_on_empty_input` are the three cases of the fifth. `reads_realistic_record_dict_shape` is the last three.

`test_exact_mcnemar_is_still_here` asked `exact_mcnemar_p(0, 0) == 1.0`. `test_assay_stats.py` and `test_assay_control_plane.py` ask the same, so the line goes here and the assertion stays.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
