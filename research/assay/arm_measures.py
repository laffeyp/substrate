# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The per-arm measures the report folds from CaseResults: pass^k cells, the repro 2x2 and kappa."""

from collections.abc import Sequence
from dataclasses import dataclass, field

from research.assay.run import CaseResult
from research.assay.statistics import DeltaCI


def cell_passed(results: Sequence[CaseResult]) -> bool | None:
    from substrate.evaluation.assay_format import Verdict

    if not results:
        return None
    if any(r.result.verdict is Verdict.NO_VERDICT for r in results):
        return None
    return all(r.result.passed for r in results)


@dataclass(frozen=True)
class Mid:
    arm: str
    role: str
    n_cases: int
    passes: int
    pass_rate: float
    pass_at_1: float
    complete: bool
    delta_vs_control: float | None
    b: int | None
    c: int | None
    mcnemar_p: float | None
    dci: DeltaCI | None
    completion: int
    elapsed: int
    inference: int
    calls: int
    estimated: bool
    repro_2x2: dict[str, int] | None
    repro_kappa: float | None
    repro_agreement_rate: float | None
    mean_recall_at_k: float | None
    full_recall_at_k_rate: float | None
    n_attempted: int = 0
    n_no_verdict: int = 0
    graded_rate: float = 0.0
    verdict_counts: dict[str, int] = field(default_factory=dict)
    reason_counts: dict[str, int] = field(default_factory=dict)


_REPRODUCED = "reproduced"
_RESOLVED = "resolved"


def extract_reason(detail: str) -> str:
    marker = " reason="
    if marker in detail:
        return detail.rsplit(marker, 1)[1].strip()
    return ""


def repro_aggregate(
    results: Sequence[CaseResult],
) -> tuple[dict[str, int] | None, float | None, float | None]:
    a = b = c = d = 0
    for r in results:
        repro = r.reproduction or ""
        if repro == _RESOLVED and r.result.passed:
            a += 1
        elif repro == _RESOLVED and not r.result.passed:
            b += 1
        elif repro == _REPRODUCED and r.result.passed:
            c += 1
        elif repro == _REPRODUCED and not r.result.passed:
            d += 1

    n = a + b + c + d
    if n == 0:
        return None, None, None

    twox2 = {
        "resolved_and_passed": a,
        "resolved_and_failed": b,
        "reproduced_and_passed": c,
        "reproduced_and_failed": d,
    }
    agreement = (a + d) / n
    p_e = ((a + b) * (a + c) + (c + d) * (b + d)) / (n * n)
    if abs(1.0 - p_e) < 1e-12:
        return twox2, None, agreement
    kappa = (agreement - p_e) / (1.0 - p_e)
    return twox2, kappa, agreement


def arm_trial_bools(
    results: Sequence[CaseResult], arm_name: str, case_ids: Sequence[str]
) -> dict[str, list[bool]]:
    out: dict[str, list[bool]] = {}
    for cid in case_ids:
        cell = sorted(
            (r for r in results if r.arm == arm_name and r.case_id == cid), key=lambda r: r.trial
        )
        if cell:
            out[cid] = [r.result.passed for r in cell]
    return out
