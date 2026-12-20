# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Rebuilds a finished run's assay report from its cells file and sidecar files."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import msgspec

from substrate_assays.assay_format import (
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
    raise RuntimeError(
        "this Suite was reconstructed from cells.jsonl for reporting; its arms are not runnable"
    )


def _stub_oracle() -> LogProjectionOracle:
    return LogProjectionOracle(extract=lambda _record: None)


def _suite_from_meta_coding(meta: dict[str, Any]) -> Suite:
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
    control_arm = str(meta.get("control_arm") or meta.get("arm_name") or "swebench_solver")
    roles = _roles_by_arm(rows)
    roles.setdefault(control_arm, str(meta.get("role", "full")))
    cases = _cases_of_sidecar(cases_sidecar) or _cases_of_rows(rows)
    if not cases:
        raise ValueError(
            "cannot reconstruct a SWE-bench Suite: neither .cases.json nor rows carry any case_id"
        )
    return Suite(
        name=str(meta.get("name", "swebench")),
        version=str(meta.get("version", "0.1")),
        cases=cases,
        arms=tuple(Arm(name, _stub_arm_build, role=role) for name, role in roles.items()),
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


def _roles_by_arm(rows: list[dict[str, Any]]) -> dict[str, str]:
    roles: dict[str, str] = {}
    for row in rows:
        name = str(row.get("arm", ""))
        if name and name not in roles:
            roles[name] = str(row.get("role", "full"))
    return roles


def _cases_of_sidecar(entries: list[dict[str, Any]]) -> tuple[Case, ...]:
    return tuple(
        _reported_case(str(entry["case_id"]), str(entry.get("instance_id", entry["case_id"])))
        for entry in entries
    )


def _cases_of_rows(rows: list[dict[str, Any]]) -> tuple[Case, ...]:
    case_ids = dict.fromkeys(case_id for row in rows if (case_id := str(row.get("case_id", ""))))
    return tuple(_reported_case(case_id, case_id) for case_id in case_ids)


def _reported_case(case_id: str, instance_id: str) -> Case:
    return Case(case_id=case_id, payload={}, ground_truth={"instance_id": instance_id})


def suite_from_meta(
    meta: dict[str, Any],
    *,
    rows: list[dict[str, Any]] | None = None,
    cases_sidecar: list[dict[str, Any]] | None = None,
) -> Suite:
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
    report, meta = report_from_cells(cells_path)
    write_report(
        cells_path,
        ReportFile(meta=meta, report=msgspec.to_builtins(report)),
    )
    return report, meta
