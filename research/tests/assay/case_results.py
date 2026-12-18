# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Builds case results and a bare suite for the assay report tests."""

from __future__ import annotations

from research.assay.oracle import EXTERNAL_GRADER, Result
from substrate.evaluation.assay_format import Verdict
from research.assay.run import CaseResult, UsageTotals
from research.assay.suite import FULL, Arm, Case, Suite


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
