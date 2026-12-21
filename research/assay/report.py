# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Builds a suite's per-arm report: pass rates, usage, and paired statistics against control."""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field

from research.assay.arm_measures import ArmCells, repro_aggregate
from research.assay.control_check import PASS, ControlRanCheck, check_control_ran
from research.assay.run import CaseResult
from research.assay.statistics import DeltaCI, benjamini_hochberg, bootstrap_delta_pass_k
from research.assay.suite import Arm, Suite
from substrate_assays.assay_format import Verdict


def exact_mcnemar_p(b: int, c: int) -> float:
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    tail = sum(math.comb(n, i) for i in range(k + 1)) * (0.5**n)
    return min(1.0, 2.0 * tail)


@dataclass(frozen=True)
class ArmReport:
    arm: str
    role: str
    n_cases: int
    passes: int
    pass_rate: float
    pass_at_1: float
    complete: bool
    delta_vs_control: float | None
    discordant_control_only: int | None
    discordant_arm_only: int | None
    p_value: float | None
    delta_pass_k: float | None
    ci_low: float | None
    ci_high: float | None
    bootstrap_p: float | None
    equivalence: str | None
    fdr_significant: bool | None
    completion_tokens: int
    elapsed_ms: int
    inference_ms: int
    model_calls: int
    estimated_usage: bool
    model_ensemble_id: str = ""
    split_id: str = ""
    repro_2x2: dict[str, int] | None = None
    repro_kappa: float | None = None
    repro_agreement_rate: float | None = None
    resolve_per_call: float | None = None
    mean_recall_at_k: float | None = None
    full_recall_at_k_rate: float | None = None
    n_attempted: int = 0
    n_no_verdict: int = 0
    graded_rate: float = 0.0
    verdict_counts: dict[str, int] = field(default_factory=dict)
    reason_counts: dict[str, int] = field(default_factory=dict)


@dataclass(frozen=True)
class RunUnpublishable:
    arm: str
    graded_rate: float
    threshold: float
    reason: str


@dataclass(frozen=True)
class Report:
    suite: str
    version: str
    primary_metric: str
    null_rule: str
    control_check: ControlRanCheck
    arms: tuple[ArmReport, ...]
    control_arm: str | None = None
    unpublishable: tuple[RunUnpublishable, ...] = ()


class _Comparison:
    def __init__(self, control_only: int, arm_only: int, n_paired: int, interval: DeltaCI) -> None:
        self._control_only = control_only
        self._arm_only = arm_only
        self._n_paired = n_paired
        self._interval = interval

    @property
    def control_only(self) -> int:
        return self._control_only

    @property
    def arm_only(self) -> int:
        return self._arm_only

    @property
    def n_paired(self) -> int:
        return self._n_paired

    @property
    def interval(self) -> DeltaCI:
        return self._interval


def build_report(
    suite: Suite,
    results: Sequence[CaseResult],
    *,
    model_ensemble_id: str = "",
    split_id: str = "",
    graded_rate_floor: float | None = None,
) -> Report:
    floor = None if graded_rate_floor is None else float(graded_rate_floor)
    check = check_control_ran(results, suite)
    case_ids = [case.case_id for case in suite.cases]
    cells = {
        arm.name: ArmCells(case_ids, [result for result in results if result.arm == arm.name])
        for arm in suite.arms
    }
    comparisons = (
        _comparisons(suite, cells, floor=1.0 if floor is None else floor)
        if check.state == PASS
        else {}
    )
    significant = _significant_arms(comparisons)
    arms = tuple(
        _arm_report(
            arm,
            cells[arm.name],
            comparisons.get(arm.name),
            is_significant=arm.name in significant,
            model_ensemble_id=model_ensemble_id,
            split_id=split_id,
        )
        for arm in suite.arms
    )
    return Report(
        suite=suite.name,
        version=suite.version,
        primary_metric=suite.primary_metric,
        control_arm=suite.control_arm,
        null_rule=suite.null_rule,
        control_check=check,
        arms=arms,
        unpublishable=() if floor is None else _below_floor(arms, floor),
    )


def _comparisons(
    suite: Suite, cells: Mapping[str, ArmCells], *, floor: float
) -> dict[str, _Comparison]:
    if suite.control_arm is None or not cells[suite.control_arm].does_meet_floor(floor):
        return {}
    control = cells[suite.control_arm]
    return {
        name: _compare(arm, control, suite)
        for name, arm in cells.items()
        if name != suite.control_arm and arm.does_meet_floor(floor)
    }


def _compare(arm: ArmCells, control: ArmCells, suite: Suite) -> _Comparison:
    answers = [(control.passed(case_id), arm.passed(case_id)) for case_id in arm.case_ids]
    return _Comparison(
        control_only=answers.count((True, False)),
        arm_only=answers.count((False, True)),
        n_paired=sum(1 for answer in answers if None not in answer),
        interval=bootstrap_delta_pass_k(
            arm.trial_passes(),
            control.trial_passes(),
            k=suite.pass_k,
            margin=suite.equivalence_margin,
            seed=0,
        ),
    )


def _significant_arms(comparisons: Mapping[str, _Comparison]) -> set[str]:
    rejected = benjamini_hochberg(
        [comparison.interval.p_two_sided for comparison in comparisons.values()], alpha=0.05
    )
    return {name for name, is_rejected in zip(comparisons, rejected, strict=True) if is_rejected}


def _arm_report(
    arm: Arm,
    cells: ArmCells,
    comparison: _Comparison | None,
    *,
    is_significant: bool,
    model_ensemble_id: str,
    split_id: str,
) -> ArmReport:
    graded = cells.graded
    passes = sum(graded)
    n_attempted = len(cells.case_ids)
    n_no_verdict = cells.verdict_counts.get(Verdict.NO_VERDICT, 0)
    usages = [result.usage for result in cells.results]
    model_calls = sum(usage.model_calls for usage in usages)
    reproduction = repro_aggregate(cells.results)
    paired = comparison if comparison is not None and comparison.n_paired else None
    interval = comparison.interval if comparison is not None else None
    return ArmReport(
        arm=arm.name,
        role=arm.role,
        n_cases=len(graded),
        passes=passes,
        pass_rate=passes / len(graded) if graded else 0.0,
        pass_at_1=cells.pass_at_1,
        complete=len(graded) == n_attempted,
        delta_vs_control=(paired.arm_only - paired.control_only) / paired.n_paired
        if paired
        else None,
        discordant_control_only=paired.control_only if paired else None,
        discordant_arm_only=paired.arm_only if paired else None,
        p_value=exact_mcnemar_p(paired.control_only, paired.arm_only) if paired else None,
        delta_pass_k=interval.delta if interval else None,
        ci_low=interval.ci_low if interval else None,
        ci_high=interval.ci_high if interval else None,
        bootstrap_p=interval.p_two_sided if interval else None,
        equivalence=interval.verdict if interval else None,
        fdr_significant=is_significant if interval else None,
        completion_tokens=sum(usage.completion_tokens for usage in usages),
        elapsed_ms=sum(result.elapsed_ms for result in cells.results),
        inference_ms=sum(usage.inference_ms for usage in usages),
        model_calls=model_calls,
        estimated_usage=any(usage.estimated for usage in usages),
        model_ensemble_id=model_ensemble_id,
        split_id=split_id,
        repro_2x2=reproduction.table,
        repro_kappa=reproduction.kappa,
        repro_agreement_rate=reproduction.rate,
        resolve_per_call=passes / model_calls if model_calls > 0 else None,
        mean_recall_at_k=cells.mean_recall,
        full_recall_at_k_rate=cells.full_recall_rate,
        n_attempted=n_attempted,
        n_no_verdict=n_no_verdict,
        graded_rate=(n_attempted - n_no_verdict) / n_attempted,
        verdict_counts=cells.verdict_counts,
        reason_counts=cells.reason_counts,
    )


def _below_floor(arms: Sequence[ArmReport], floor: float) -> tuple[RunUnpublishable, ...]:
    return tuple(
        RunUnpublishable(
            arm=arm.arm,
            graded_rate=arm.graded_rate,
            threshold=floor,
            reason=(
                f"graded {arm.n_attempted - arm.n_no_verdict} of {arm.n_attempted} attempted "
                f"cells ({arm.graded_rate:.3f}) below pre-registered floor "
                f"{floor:.3f} — {arm.n_no_verdict} cells carried NO_VERDICT; run is not "
                "confirmatory."
            ),
        )
        for arm in arms
        if arm.graded_rate < floor
    )
