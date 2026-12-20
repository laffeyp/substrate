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
