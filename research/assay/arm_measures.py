# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The per-arm measures the report folds from CaseResults: pass^k cells, the repro 2x2 and kappa."""

from collections.abc import Sequence
from dataclasses import dataclass, field

from research.assay.run import CaseResult
from research.assay.statistics import DeltaCI


def cell_passed(results: Sequence[CaseResult]) -> bool | None:
    """pass^k reliability for one (Arm, Case) cell: passes iff every trial passed. None if the
    cell has no results (the Arm did not run this Case) OR if any trial carries a NO_VERDICT
    verdict (design v3, ratified 2026-08-10: silence is not fail; a NO_VERDICT cell is
    ungraded and drops out of the resolve-rate denominator, not into it). Old-shape rows read
    off pre-v3 cells never carry NO_VERDICT, so this is a no-op there."""
    from substrate.assay_format import Verdict

    if not results:
        return None
    if any(r.result.verdict is Verdict.NO_VERDICT for r in results):
        return None
    return all(r.result.passed for r in results)


@dataclass(frozen=True)
class Mid:
    """Per-Arm intermediate, computed before BH-FDR (which needs every non-control arm's p at once)."""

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
    """Pull the trailing `reason=<name>` marker out of a Result.detail line (the shape
    `SwebenchRecordOracle.grade` writes when the harness returned NO_VERDICT). Empty string
    if no marker is present; the caller falls back to a safe default."""
    marker = " reason="
    if marker in detail:
        return detail.rsplit(marker, 1)[1].strip()
    return ""


def repro_aggregate(
    results: Sequence[CaseResult],
) -> tuple[dict[str, int] | None, float | None, float | None]:
    """Aggregate the SWE-bench repro-vs-oracle 2x2 for one arm's CaseResults.

    Keys: `resolved_and_passed` / `resolved_and_failed` / `reproduced_and_passed` /
    `reproduced_and_failed`. Cells with `reproduction == "other"` (or unset — coding rows, pre-158
    rows) are excluded — they carry no signal for the tiebreak question the number answers.

    Cohen's κ:
        p_o = (a+d) / n  (observed agreement — the diagonal)
        p_e = ((a+b)(a+c) + (c+d)(b+d)) / n^2   (chance agreement from the marginals)
        κ = (p_o - p_e) / (1 - p_e)
    Returns `None` on any degenerate case:
      - n == 0 (no repro-signalling cells at all)
      - 1 - p_e == 0 (both marginals collapse to a single row/col — the marginals promise 100%
        chance agreement, so κ is undefined; the classic Cohen 1960 degenerate case)

    Raw agreement rate (a+d)/n is returned alongside κ for continuity. Both are `None` when the
    2x2 itself is `None` (no repro data) so downstream readers can distinguish "no signal" from
    "signal was zero".
    """
    a = b = c = d = 0
    for r in results:
        # Compare against the enum's canonical wire form ONLY (Reproduction.RESOLVED.value =
        # "resolved"; Reproduction.REPRODUCED.value = "reproduced"). Sprint 158 review F2:
        # `.lower()` was hiding a real drift signal (a non-canonical case on the wire is a
        # vocabulary_change_required-shaped event, not a typo the aggregator should paper over).
        # Every WRITER goes through msgspec.to_builtins on a Reproduction enum, so lowercase is
        # the contract; anything else was produced out-of-band and must not enter the 2x2.
        repro = r.reproduction or ""
        if repro == _RESOLVED and r.result.passed:
            a += 1
        elif repro == _RESOLVED and not r.result.passed:
            b += 1
        elif repro == _REPRODUCED and r.result.passed:
            c += 1
        elif repro == _REPRODUCED and not r.result.passed:
            d += 1
        # "other" / "" / any non-canonical value: excluded from the 2x2 (no signal or drift).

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
        # Marginals collapse to one row or column — chance agreement is 100%, κ undefined. Report
        # the 2x2 + raw agreement, leave κ as None (Cohen 1960 degenerate case).
        return twox2, None, agreement
    kappa = (agreement - p_e) / (1.0 - p_e)
    return twox2, kappa, agreement


def arm_trial_bools(
    results: Sequence[CaseResult], arm_name: str, case_ids: Sequence[str]
) -> dict[str, list[bool]]:
    """case_id -> per-trial pass booleans for (arm, case), trial-ordered. Cases the Arm never ran are
    omitted, so the bootstrap pairs only Cases both arms graded."""
    out: dict[str, list[bool]] = {}
    for cid in case_ids:
        cell = sorted(
            (r for r in results if r.arm == arm_name and r.case_id == cid), key=lambda r: r.trial
        )
        if cell:
            out[cid] = [r.result.passed for r in cell]
    return out
