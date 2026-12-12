# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""A cells JSONL (+ its `.meta.json`) -> an assay Report — the canonical "read a finished assay run"
seam, so the CLI (`research/scripts/bench_coding.py report`) and the substrate-ui server share ONE
implementation and the arm matrix can't drift between them.

Reconstructs CaseResults from the incrementally-written rows (null compute -> 0; a salvage/fail cell
legitimately made no calls) and the Suite from the meta sidecar + the pre-registered coding bank,
then runs the same `build_report`. Coding-assay-specific for now (it knows the coding bank); other
assay types reconstruct their own suite when they exist."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import msgspec

from substrate.assay_format import (
    CODING_ASSAY_KIND,
    SWEBENCH_ASSAY_KIND,
    ReportFile,
    Verdict,
    provenance_status,
    read_cases_sidecar,
    read_meta,
    read_rows,
    write_report,
)
from research.assay.coding import coding_suite
from research.assay.coding_problems import coding_problem_bank
from research.assay.oracle import EXTERNAL_GRADER, LogProjectionOracle, Result
from research.assay.report import Report, build_report
from research.assay.run import CaseResult, UsageTotals
from research.assay.suite import Arm, Case, Suite, Topology


def caseresult_from_row(r: dict[str, Any]) -> CaseResult:
    """One JSONL row -> a CaseResult. Null compute (salvage/fail cells — no calls MADE) coerces to 0
    for the totals; the report's compute axis then reflects only what was measured. `reproduction`
    reads the optional column added by the confirmatory runner.

    Design v3 (ratified 2026-08-10): rows carry a typed `verdict` field
    (pass / fail / no_verdict). Rows without the field are pre-v3 and fall back to `passed`
    (True -> PASS, False -> FAIL) — no old row carried NO_VERDICT because the pre-v3 shape
    rolled harness silence into passed=False."""
    verdict_raw = r.get("verdict")
    if verdict_raw is not None:
        verdict = Verdict(str(verdict_raw))
    else:
        verdict = Verdict.PASS if bool(r["passed"]) else Verdict.FAIL
    recall = r.get("recall_at_k")
    recall = float(recall) if recall is not None else None
    full_recall = r.get("full_recall_at_k")
    full_recall = bool(full_recall) if full_recall is not None else None
    return CaseResult(
        arm=str(r["arm"]),
        role=str(r["role"]),
        case_id=str(r["case_id"]),
        trial=int(r["trial"]),
        result=Result(
            verdict=verdict,
            score=1.0 if verdict is Verdict.PASS else 0.0,
            metric="resolved-held-out",
            oracle_class=EXTERNAL_GRADER,
            replayable=False,
            detail=str(r.get("source", "")),
            reason=str(r.get("reason", "") or ""),
            recall_at_k=recall,
            full_recall_at_k=full_recall,
        ),
        usage=UsageTotals(
            prompt_tokens=int(r.get("prompt_tokens") or 0),
            completion_tokens=int(r.get("completion_tokens") or 0),
            inference_ms=int(r.get("inference_ms") or 0),
            model_calls=int(r.get("model_calls") or 0),
            estimated=bool(r.get("estimated", False)),
        ),
        elapsed_ms=int(r.get("elapsed_ms") or 0),
        root=str(r.get("root", "")),
        reproduction=str(r.get("reproduction", "") or ""),
    )


def _stub_arm_build(_case: Case) -> Topology:
    """A cells-reconstructed Suite is for REPORTING only — `build_report` never calls `Arm.build`
    (it walks results). This stub trips a runtime error if a caller accidentally treats a
    reconstructed Suite as runnable, so the write-side and read-side of the assay layer don't share
    an accidental door."""
    raise RuntimeError(
        "this Suite was reconstructed from cells.jsonl for reporting; its arms are not runnable"
    )


def _stub_oracle() -> LogProjectionOracle:
    """Report-only oracle placeholder — `build_report` reads the recorded `CaseResult` grades, not
    the Suite's oracle. Constructing a real ExternalGraderOracle here would require a live
    report_dir and a dataset_name pointing at the harness, which the report path has no business
    needing."""
    return LogProjectionOracle(extract=lambda _record: None)


def _suite_from_meta_coding(meta: dict[str, Any]) -> Suite:
    """The pre- shape kept intact for `assay_kind == "coding"` (the default). Model names
    are labels; the arm STRUCTURE (strong control + the ablation ladder) is what `build_report`
    pairs on."""
    problems = coding_problem_bank()
    n = int(meta.get("n_problems", len(problems)))
    return coding_suite(
        problems[:n],
        strong_model=str(meta.get("strong_model", "strong")),
        weak_models=list(meta.get("weak_models", ["weak"])),
        equivalence_margin=float(meta.get("margin", 0.1)),
        pass_k=int(meta.get("pass_k", 1)),
    )


def _suite_from_meta_swebench(
    meta: dict[str, Any],
    rows: list[dict[str, Any]],
    cases_sidecar: list[dict[str, Any]],
) -> Suite:
    """Reconstruct a SWE-bench Suite for report generation.

    The confirmatory runner (`research/scripts/assay_swebench_confirmatory.py`) writes three
    files per sweep: `<name>.jsonl` (one row per (arm, case, trial) cell), `<name>.meta.json`
    (config + fingerprint + arm/margin/pass_k), and `<name>.cases.json` (the per-case sidecar for
    reconstruction without re-cloning). This branch reads the last two — the arm structure comes
    from the observed cell rows (so a mid-flight resume grades whatever actually ran, not what
    meta was configured to run), and the case set comes from the sidecar; a missing sidecar falls
    back to the case_ids observed in the rows, which is sufficient for the paired McNemar /
    bootstrap but drops the instance-level metadata a substrate-ui pane would render.

    The oracle is a stub. `build_report` (assay/report.py:152-297) never calls `oracle.grade` — it
    walks the `CaseResult` list which already carries the recorded grade. Constructing a real
    `swebench_record_oracle` here would need a live Docker report directory and a dataset name that
    the READ path has no business owning; the write path (the confirmatory runner) is where the
    oracle actually lives.
    """
    control_arm = str(meta.get("control_arm") or meta.get("arm_name") or "swebench_solver")

    observed_arms: dict[str, str] = {}
    for row in rows:
        name = str(row.get("arm", ""))
        if name and name not in observed_arms:
            observed_arms[name] = str(row.get("role", "full"))
    if control_arm not in observed_arms:
        observed_arms[control_arm] = str(meta.get("role", "full"))

    if cases_sidecar:
        cases: tuple[Case, ...] = tuple(
            Case(
                case_id=str(entry["case_id"]),
                payload={},
                ground_truth={"instance_id": str(entry.get("instance_id", entry["case_id"]))},
            )
            for entry in cases_sidecar
        )
    else:
        seen: dict[str, None] = {}
        for row in rows:
            cid = str(row.get("case_id", ""))
            if cid and cid not in seen:
                seen[cid] = None
        cases = tuple(
            Case(case_id=cid, payload={}, ground_truth={"instance_id": cid}) for cid in seen
        )
    if not cases:
        raise ValueError(
            "cannot reconstruct a SWE-bench Suite: neither .cases.json nor rows carry any case_id"
        )

    arms = tuple(Arm(name=n, role=r, build=_stub_arm_build) for n, r in observed_arms.items())
    return Suite(
        name=str(meta.get("name", "swebench")),
        version=str(meta.get("version", "0.1")),
        cases=cases,
        arms=arms,
        oracle=_stub_oracle(),
        control_arm=control_arm,
        primary_metric=str(meta.get("primary_metric", "resolved")),
        null_rule=str(
            meta.get(
                "null_rule",
                "reconstructed from cells; the original run's null_rule is authoritative",
            )
        ),
        equivalence_margin=float(meta.get("margin", 0.1)),
        pass_k=int(meta.get("pass_k", 1)),
    )


def suite_from_meta(
    meta: dict[str, Any],
    *,
    rows: list[dict[str, Any]] | None = None,
    cases_sidecar: list[dict[str, Any]] | None = None,
) -> Suite:
    """Dispatch on `meta.get("assay_kind")`. The default is `"coding"` so
    pre-152 cells files (which never wrote the key) read the same way they always did. The
    `"swebench"` branch reconstructs from the `.cases.json` sidecar the confirmatory runner writes
    (gap #7); rows are used to recover the observed arm structure so a report grades
    whatever actually ran, not what meta was configured to run.

    A new `assay_kind` value raises rather than silently coding-parsing SWE-bench data. That's the
    signal-not-guess posture — an unknown assay kind is a versioning event, not a fallback."""
    kind = str(meta.get("assay_kind", CODING_ASSAY_KIND))
    if kind == CODING_ASSAY_KIND:
        return _suite_from_meta_coding(meta)
    if kind == SWEBENCH_ASSAY_KIND:
        return _suite_from_meta_swebench(meta, rows or [], cases_sidecar or [])
    raise ValueError(
        f"unknown assay_kind {kind!r} in meta.json — supported: "
        f"{sorted((CODING_ASSAY_KIND, SWEBENCH_ASSAY_KIND))!r}. Add a branch to suite_from_meta."
    )


def report_from_cells(cells_path: Path) -> tuple[Report, dict[str, Any]]:
    """The whole read: rows + meta -> (Report, meta). The Report carries both currencies, the
    harsher delta_vs_control + McNemar, the pass@1 bootstrap + margin-verdict + FDR.
    `meta['_provenance']` flags whether the recorded config (the margin the verdict binds to) is
    verified / tampered / unverified — so a post-hoc-edited margin cannot silently drive a
    confirmatory verdict.

    Threads `meta.get("graded_rate_floor")` (stored by the confirmatory runner when a
    pre-registration is present) into `build_report` so the `RunUnpublishable` branch fires
    on a configured floor; when the meta carries no floor, `build_report` sees `None` and
    falls back to the arm-completeness gate."""
    meta = read_meta(cells_path)
    rows = read_rows(cells_path)
    cases_sidecar = read_cases_sidecar(cells_path)
    meta["_provenance"] = provenance_status(meta, rows)
    results = [caseresult_from_row(r) for r in rows]
    graded_rate_floor = meta.get("graded_rate_floor")
    return build_report(
        suite_from_meta(meta, rows=rows, cases_sidecar=cases_sidecar),
        results,
        graded_rate_floor=graded_rate_floor,
    ), meta


def write_report_file(cells_path: Path) -> tuple[Report, dict[str, Any]]:
    """`report_from_cells`, and the result written beside the cells file as `report.json`
    (see `substrate.assay_format.report_path`), where the daemon reads it. Returns what
    `report_from_cells` returns."""
    report, meta = report_from_cells(cells_path)
    write_report(
        cells_path,
        ReportFile(meta=meta, report=msgspec.to_builtins(report)),
    )
    return report, meta
