# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Repro-vs-oracle 2x2 + Cohen's kappa aggregation on ArmReport (sprint 158).

Pins the four cell counts, the raw agreement rate, and the chance-corrected kappa across the
edge cases that matter: the trusted repro (high kappa), the trivially-passing repro (high
raw agreement, kappa near zero — the exact false-positive that motivated the metric per
docs/swebench/swebench-solver-design.md §5), the "no signal" fallbacks, and the degenerate marginal
that makes kappa undefined.

Constructs `CaseResult`s directly so the test scope is the aggregation logic, not the
downstream reporting pipeline (which `test_assay_control_plane.py` and `test_assay_cells.py`
already cover end-to-end).
"""

from __future__ import annotations

import pytest

from research.assay.arm_measures import repro_aggregate
from research.assay.report import exact_mcnemar_p
from research.tests.assay.case_results import cr


def test_repro_aggregate_perfect_agreement_yields_kappa_one():
    rows = [cr(True, "resolved") for _ in range(3)] + [cr(False, "reproduced") for _ in range(2)]
    twox2, kappa, agree = repro_aggregate(rows)
    assert twox2 == {
        "resolved_and_passed": 3,
        "resolved_and_failed": 0,
        "reproduced_and_passed": 0,
        "reproduced_and_failed": 2,
    }
    assert agree == pytest.approx(1.0)
    assert kappa == pytest.approx(1.0)


def test_repro_aggregate_trivially_passing_repro_raw_agreement_collapses_to_oracle_rate():
    rows = [cr(True, "resolved") for _ in range(8)] + [cr(False, "resolved") for _ in range(2)]
    twox2, kappa, agree = repro_aggregate(rows)
    assert twox2 == {
        "resolved_and_passed": 8,
        "resolved_and_failed": 2,
        "reproduced_and_passed": 0,
        "reproduced_and_failed": 0,
    }
    assert agree == pytest.approx(0.8)
    assert kappa == pytest.approx(0.0), (
        "trivially-passing repro: raw agreement is inflated by the base rate; "
        "kappa == 0 is the honest signal the metric is designed to expose"
    )


def test_repro_aggregate_undefined_kappa_on_both_marginals_collapsed():
    rows = [cr(True, "resolved") for _ in range(5)]
    twox2, kappa, agree = repro_aggregate(rows)
    assert twox2 == {
        "resolved_and_passed": 5,
        "resolved_and_failed": 0,
        "reproduced_and_passed": 0,
        "reproduced_and_failed": 0,
    }
    assert agree == pytest.approx(1.0)
    assert kappa is None


def test_repro_aggregate_all_disagreement_yields_negative_kappa():
    rows = [cr(False, "resolved") for _ in range(2)] + [cr(True, "reproduced") for _ in range(2)]
    twox2, kappa, agree = repro_aggregate(rows)
    assert twox2["resolved_and_failed"] == 2
    assert twox2["reproduced_and_passed"] == 2
    assert agree == pytest.approx(0.0)
    assert kappa == pytest.approx(-1.0)


def test_repro_aggregate_other_verdicts_excluded_from_twox2():
    rows = [cr(False, "reproduced"), cr(False, "reproduced"), cr(True, "other")]
    twox2, _kappa, _agree = repro_aggregate(rows)
    assert twox2 is not None
    assert sum(twox2.values()) == 2


def test_repro_aggregate_returns_none_on_all_other_or_empty():
    rows = [cr(True, "other"), cr(False, ""), cr(True, "")]
    twox2, kappa, agree = repro_aggregate(rows)
    assert twox2 is None and kappa is None and agree is None


def test_repro_aggregate_returns_none_on_empty_input():
    twox2, kappa, agree = repro_aggregate([])
    assert twox2 is None and kappa is None and agree is None


def test_repro_aggregate_moderate_agreement_gives_moderate_kappa():
    rows = (
        [cr(True, "resolved") for _ in range(4)]
        + [cr(False, "resolved")]
        + [cr(True, "reproduced")]
        + [cr(False, "reproduced") for _ in range(4)]
    )
    _twox2, kappa, agree = repro_aggregate(rows)
    assert agree == pytest.approx(0.8)
    assert kappa == pytest.approx(0.6)


def test_repro_aggregate_excludes_non_canonical_case_as_drift():
    rows = [cr(True, "RESOLVED"), cr(False, "Reproduced")]
    twox2, kappa, agree = repro_aggregate(rows)
    assert twox2 is None
    assert kappa is None
    assert agree is None


def test_repro_aggregate_reads_realistic_record_dict_shape():
    from research.assay.run import project_reproduction_for_selected

    record = [
        {
            "kind": "SelectedPatch",
            "payload": {"slot": 1, "model_patch": "diff...", "reason": "regression"},
        },
        {
            "kind": "TestResults",
            "payload": {
                "slot": 0,
                "regression_passed": True,
                "reproduction": "reproduced",
                "summary": "",
            },
        },
        {
            "kind": "TestResults",
            "payload": {
                "slot": 1,
                "regression_passed": True,
                "reproduction": "resolved",
                "summary": "",
            },
        },
    ]
    assert project_reproduction_for_selected(record) == "resolved"

    assert project_reproduction_for_selected([]) == ""

    orphan = [
        {"kind": "SelectedPatch", "payload": {"slot": 3, "model_patch": "", "reason": ""}},
        {
            "kind": "TestResults",
            "payload": {
                "slot": 0,
                "regression_passed": False,
                "reproduction": "other",
                "summary": "",
            },
        },
    ]
    assert project_reproduction_for_selected(orphan) == ""

    multiround = [
        {"kind": "SelectedPatch", "payload": {"slot": 0, "model_patch": "", "reason": ""}},
        {
            "kind": "TestResults",
            "payload": {
                "slot": 0,
                "regression_passed": False,
                "reproduction": "reproduced",
                "summary": "",
            },
        },
        {
            "kind": "TestResults",
            "payload": {
                "slot": 0,
                "regression_passed": True,
                "reproduction": "resolved",
                "summary": "",
            },
        },
    ]
    assert project_reproduction_for_selected(multiround) == "resolved"


def test_exact_mcnemar_is_still_here():
    assert exact_mcnemar_p(0, 0) == 1.0
