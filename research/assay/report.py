# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Report + paired statistics — Sprint 4 output.

Per-Arm pass-rate over the Suite; each non-control Arm compared to the control by an EXACT McNemar
test PAIRED across Cases (design §4.6 — pairing removes between-Case variance; the exact binomial
handles the small discordant counts a real run produces). Measurements are reported SEPARATELY:
quality (pass rate), completion tokens, elapsed wall-clock (`elapsed_ms` — the latency axis, where N
concurrent Producers show up as a DROP), and summed inference time (`inference_ms` — a work measure
that overcounts under concurrency, never read as latency). Never fused; none is a cost. The
delta-vs-control is GATED by the control-ran conformance check (Sprint 3): no control on the log, no
delta — the value stays None and the check state says why.

The PRIMARY significance surface is a PAIRED two-level bootstrap on Δ-pass^k (`stats`): resample
Cases, then trials within each Case, so trial-level uncertainty is CARRIED, not collapsed. A TOST
equivalence verdict against the Suite's PRE-REGISTERED margin distinguishes superior / equivalent
(CI inside ±margin — a REAL null) / inferior / inconclusive — non-significance is never silently
read as "no effect" (the crack the external review caught). Multiplicity across the arm matrix is
controlled by Benjamini-Hochberg FDR. The exact McNemar p-value is kept as a SECONDARY binary
cross-check. The bootstrap is seeded, so the Report is REPEATABLE (same results -> same CI).
"""

import math
from collections import Counter
from collections.abc import Sequence
from dataclasses import dataclass, field

from research.assay.arm_measures import (
    Mid,
    arm_trial_bools,
    cell_passed,
    extract_reason,
    repro_aggregate,
)
from research.assay.control_check import PASS, ControlRanCheck, check_control_ran
from research.assay.run import CaseResult
from research.assay.statistics import DeltaCI, benjamini_hochberg, bootstrap_delta_pass_k
from research.assay.suite import Suite
from substrate.evaluation.assay_format import REASON_HARNESS_ERROR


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


def build_report(
    suite: Suite,
    results: Sequence[CaseResult],
    *,
    model_ensemble_id: str = "",
    split_id: str = "",
    graded_rate_floor: float | None = None,
) -> Report:
    check = check_control_ran(results, suite)
    case_ids = [c.case_id for c in suite.cases]

    def cell_map(arm_name: str) -> dict[str, bool | None]:
        return {
            cid: cell_passed([r for r in results if r.arm == arm_name and r.case_id == cid])
            for cid in case_ids
        }

    control_arm_name = suite.control_arm
    _has_control = check.state == PASS and control_arm_name is not None
    if _has_control and control_arm_name is not None:
        control_map = cell_map(control_arm_name)
        control_bools = arm_trial_bools(results, control_arm_name, case_ids)
    else:
        control_map = {}
        control_bools = {}
    effective_floor = 1.0 if graded_rate_floor is None else float(graded_rate_floor)
    n_cases_total = len(case_ids)

    def _meets_floor(cells: dict[str, bool | None]) -> bool:
        if n_cases_total == 0:
            return True
        n_graded = sum(1 for cid in case_ids if cells.get(cid) is not None)
        return (n_graded / n_cases_total) >= effective_floor

    control_meets_floor = _has_control and _meets_floor(control_map)

    mids: list[Mid] = []
    for arm in suite.arms:
        cells = cell_map(arm.name)
        graded = [cid for cid in case_ids if cells[cid] is not None]
        passes = sum(1 for cid in graded if cells[cid])
        n = len(graded)
        arm_complete = n == len(case_ids)
        arm_meets_floor = _meets_floor(cells)
        arm_results = [r for r in results if r.arm == arm.name]

        delta_vs_control: float | None = None
        b_val: int | None = None
        c_val: int | None = None
        p_val: float | None = None
        dci: DeltaCI | None = None
        if (
            _has_control
            and arm.name != suite.control_arm
            and arm_meets_floor
            and control_meets_floor
        ):
            b = c = control_passes = arm_passes = paired = 0
            for cid in case_ids:
                cm = control_map.get(cid)
                am = cells.get(cid)
                if cm is None or am is None:
                    continue
                paired += 1
                control_passes += 1 if cm else 0
                arm_passes += 1 if am else 0
                if cm and not am:
                    b += 1
                elif (not cm) and am:
                    c += 1
            if paired:
                delta_vs_control = (arm_passes - control_passes) / paired
                b_val, c_val, p_val = b, c, exact_mcnemar_p(b, c)
            dci = bootstrap_delta_pass_k(
                arm_trial_bools(results, arm.name, case_ids),
                control_bools,
                k=suite.pass_k,
                margin=suite.equivalence_margin,
                seed=0,
            )

        twox2, kappa, agree = repro_aggregate(arm_results)
        recall_vals = [
            r.result.recall_at_k for r in arm_results if r.result.recall_at_k is not None
        ]
        full_vals = [
            r.result.full_recall_at_k for r in arm_results if r.result.full_recall_at_k is not None
        ]
        mean_recall = sum(recall_vals) / len(recall_vals) if recall_vals else None
        full_recall_rate = sum(1 for x in full_vals if x) / len(full_vals) if full_vals else None

        from substrate.evaluation.assay_format import Verdict as _V

        cell_verdicts: list[str] = []
        cell_reasons: list[str] = []
        for cid in case_ids:
            trials = [r for r in arm_results if r.case_id == cid]
            if not trials:
                cell_verdicts.append("not_run")
                continue
            if any(r.result.verdict is _V.NO_VERDICT for r in trials):
                cell_verdicts.append(_V.NO_VERDICT.value)
                for r in trials:
                    if r.result.verdict is _V.NO_VERDICT:
                        cell_reasons.append(
                            r.result.reason
                            or extract_reason(r.result.detail)
                            or REASON_HARNESS_ERROR
                        )
                continue
            if all(r.result.passed for r in trials):
                cell_verdicts.append(_V.PASS.value)
            else:
                cell_verdicts.append(_V.FAIL.value)
        verdict_ct = dict(Counter(cell_verdicts))
        reason_ct = dict(Counter(cell_reasons))
        n_attempted_v = len(case_ids)
        n_no_verdict_v = verdict_ct.get(_V.NO_VERDICT.value, 0)
        graded_denom = max(1, n_attempted_v)
        graded_rate_v = (n_attempted_v - n_no_verdict_v) / graded_denom

        mids.append(
            Mid(
                arm=arm.name,
                role=arm.role,
                n_cases=n,
                passes=passes,
                pass_rate=passes / n if n else 0.0,
                pass_at_1=(sum(1 for r in arm_results if r.result.passed) / len(arm_results))
                if arm_results
                else 0.0,
                complete=arm_complete,
                delta_vs_control=delta_vs_control,
                b=b_val,
                c=c_val,
                mcnemar_p=p_val,
                dci=dci,
                completion=sum(r.usage.completion_tokens for r in arm_results),
                elapsed=sum(r.elapsed_ms for r in arm_results),
                inference=sum(r.usage.inference_ms for r in arm_results),
                calls=sum(r.usage.model_calls for r in arm_results),
                estimated=any(r.usage.estimated for r in arm_results),
                repro_2x2=twox2,
                repro_kappa=kappa,
                repro_agreement_rate=agree,
                mean_recall_at_k=mean_recall,
                full_recall_at_k_rate=full_recall_rate,
                n_attempted=n_attempted_v,
                n_no_verdict=n_no_verdict_v,
                graded_rate=graded_rate_v,
                verdict_counts=verdict_ct,
                reason_counts=reason_ct,
            )
        )

    nonctrl = [(i, m.dci) for i, m in enumerate(mids) if m.dci is not None]
    rejects = benjamini_hochberg([dci.p_two_sided for _, dci in nonctrl], alpha=0.05)
    fdr = {nonctrl[j][0]: rejects[j] for j in range(len(nonctrl))}

    arm_reports = tuple(
        ArmReport(
            arm=m.arm,
            role=m.role,
            n_cases=m.n_cases,
            passes=m.passes,
            pass_rate=m.pass_rate,
            pass_at_1=m.pass_at_1,
            complete=m.complete,
            delta_vs_control=m.delta_vs_control,
            discordant_control_only=m.b,
            discordant_arm_only=m.c,
            p_value=m.mcnemar_p,
            delta_pass_k=(m.dci.delta if m.dci else None),
            ci_low=(m.dci.ci_low if m.dci else None),
            ci_high=(m.dci.ci_high if m.dci else None),
            bootstrap_p=(m.dci.p_two_sided if m.dci else None),
            equivalence=(m.dci.verdict if m.dci else None),
            fdr_significant=(fdr.get(i) if m.dci else None),
            completion_tokens=m.completion,
            elapsed_ms=m.elapsed,
            inference_ms=m.inference,
            model_calls=m.calls,
            estimated_usage=m.estimated,
            model_ensemble_id=model_ensemble_id,
            split_id=split_id,
            repro_2x2=m.repro_2x2,
            repro_kappa=m.repro_kappa,
            repro_agreement_rate=m.repro_agreement_rate,
            resolve_per_call=(m.passes / m.calls) if m.calls > 0 else None,
            mean_recall_at_k=m.mean_recall_at_k,
            full_recall_at_k_rate=m.full_recall_at_k_rate,
            n_attempted=m.n_attempted,
            n_no_verdict=m.n_no_verdict,
            graded_rate=m.graded_rate,
            verdict_counts=m.verdict_counts,
            reason_counts=m.reason_counts,
        )
        for i, m in enumerate(mids)
    )

    unpublishable_entries: tuple[RunUnpublishable, ...] = ()
    if graded_rate_floor is not None:
        entries: list[RunUnpublishable] = []
        floor = float(graded_rate_floor)
        for m in mids:
            if m.graded_rate < floor:
                n_missing = m.n_attempted - (m.n_attempted - m.n_no_verdict)
                entries.append(
                    RunUnpublishable(
                        arm=m.arm,
                        graded_rate=m.graded_rate,
                        threshold=floor,
                        reason=(
                            f"graded {m.n_attempted - n_missing} of {m.n_attempted} attempted "
                            f"cells ({m.graded_rate:.3f}) below pre-registered floor "
                            f"{floor:.3f} — {n_missing} cells carried NO_VERDICT; run is not "
                            "confirmatory."
                        ),
                    )
                )
        unpublishable_entries = tuple(entries)

    return Report(
        suite=suite.name,
        version=suite.version,
        primary_metric=suite.primary_metric,
        control_arm=suite.control_arm,
        null_rule=suite.null_rule,
        control_check=check,
        arms=arm_reports,
        unpublishable=unpublishable_entries,
    )
