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
    # Every RESOLVED matches a pass and every REPRODUCED matches a fail — the trusted-repro case.
    # a=3 (resolved+passed), b=0, c=0, d=2 (reproduced+failed) -> agreement = 1.0, kappa = 1.0.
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
    # The false-positive shape docs/swebench/swebench-solver-design.md §5 warns about: repro always says
    # RESOLVED. Oracle passes 8 of 10 cases; raw agreement COLLAPSES TO THE ORACLE'S PASS RATE
    # (0.8) — a spurious "high" number anchored to how often the oracle happened to pass. But
    # Cohen's kappa is EXACTLY ZERO: chance-corrected agreement collapses because one marginal
    # (repro) is degenerate at "always RESOLVED", so p_e = p_o = 0.8 and κ = 0. This is
    # precisely why raw agreement is NOT the number and κ is: a trivially-passing repro trips a
    # loud tell (κ ≈ 0) that raw agreement (0.8) HIDES.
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
    # BOTH marginals degenerate (every row is resolved+passed) -> p_o = 1.0, p_e = 1.0,
    # (1 - p_e) = 0 -> kappa is genuinely undefined (Cohen 1960 degenerate case). Returns None.
    # The 2x2 and raw agreement are still reported (agreement = 1.0) because those are defined.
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
    # Every RESOLVED aligns with a FAIL and every REPRODUCED aligns with a PASS — perfect
    # ANTI-agreement. n=4, a=0, b=2, c=2, d=0. p_o = 0. p_e = (2*2 + 2*2)/16 = 0.5. kappa = -1.
    rows = [cr(False, "resolved") for _ in range(2)] + [cr(True, "reproduced") for _ in range(2)]
    twox2, kappa, agree = repro_aggregate(rows)
    assert twox2["resolved_and_failed"] == 2
    assert twox2["reproduced_and_passed"] == 2
    assert agree == pytest.approx(0.0)
    assert kappa == pytest.approx(-1.0)


def test_repro_aggregate_other_verdicts_excluded_from_twox2():
    # `other` (or empty, or an unrecognised string) is legitimately no-signal — excluded from
    # both the 2x2 counts and the marginals. Two REPRODUCED-FAIL + one OTHER row -> n=2 in the
    # 2x2, not 3.
    rows = [cr(False, "reproduced"), cr(False, "reproduced"), cr(True, "other")]
    twox2, _kappa, _agree = repro_aggregate(rows)
    assert twox2 is not None
    assert sum(twox2.values()) == 2


def test_repro_aggregate_returns_none_on_all_other_or_empty():
    # No signal at all -> all three returns are None. The ArmReport fields then stay None so a
    # downstream reader can distinguish "no repro data" from "signal was zero".
    rows = [cr(True, "other"), cr(False, ""), cr(True, "")]
    twox2, kappa, agree = repro_aggregate(rows)
    assert twox2 is None and kappa is None and agree is None


def test_repro_aggregate_returns_none_on_empty_input():
    # Zero cases in the arm -> None across the board. build_report never crashes on an empty arm.
    twox2, kappa, agree = repro_aggregate([])
    assert twox2 is None and kappa is None and agree is None


def test_repro_aggregate_moderate_agreement_gives_moderate_kappa():
    # A non-trivial case: 4 RESOLVED+pass, 1 RESOLVED+fail, 1 REPRODUCED+pass, 4 REPRODUCED+fail.
    # n=10, agreement = 8/10 = 0.8. Marginals split 5/5 and 5/5. Cross-check by hand:
    # p_e = (5*5 + 5*5) / 100 = 0.5. kappa = (0.8 - 0.5) / (1 - 0.5) = 0.6.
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
    # Sprint 158 review F2: the wire form is ALWAYS lowercase (Reproduction.RESOLVED.value =
    # "resolved"). A row carrying "RESOLVED" or "Reproduced" was produced out-of-band — it is
    # vocabulary drift, not a typo the aggregator should paper over. The pre-fold version
    # `.lower()`-normalised these and silently included them, hiding a real signal (a wrong
    # writer emitting mis-cased enum values). This test pins the correct posture: exclude and
    # keep the 2x2 empty so an in-loop reader can notice the drift by seeing zero repro cells.
    rows = [cr(True, "RESOLVED"), cr(False, "Reproduced")]
    twox2, kappa, agree = repro_aggregate(rows)
    assert twox2 is None
    assert kappa is None
    assert agree is None


def test_repro_aggregate_reads_realistic_record_dict_shape():
    # Sprint 158 review F1: `project_reproduction_for_selected` reads the record as a list of
    # {"kind", "payload"} dicts (what `api.read_record` yields — the on-disk JSON decoded
    # form). This test pins the projection against a hand-constructed record that mirrors what
    # the swebench_solver topology writes: a SelectedPatch pointing at slot=1 + two TestResults
    # (slot 0 and slot 1) with lowercase Reproduction.value strings (msgspec.to_builtins on the
    # enum produces the .value). Confirms the round-trip: enum -> to_builtins -> JSON -> dict
    # -> projection -> canonical lowercase string. Any change to the on-disk shape (an
    # accidental enum-as-str dump like "Reproduction.RESOLVED") would break this.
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

    # No SelectedPatch on the record -> no signal (empty), never a crash.
    assert project_reproduction_for_selected([]) == ""

    # SelectedPatch with a slot that has no matching TestResults -> empty.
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

    # LAST TestResults with matching slot wins (max_rounds > 1 emits multiple; the terminal
    # verdict is what SELECT read to pick SelectedPatch, so it's what should land in the 2x2).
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
    # sanity: sprint 158 must not have accidentally displaced the McNemar helper the earlier
    # report tests rely on.
    assert exact_mcnemar_p(0, 0) == 1.0
