# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Runs the firewalled coding assay, resuming from its cells file, and prints the report.

Usage:
    uv run python research/scripts/bench_coding.py           # run or continue, then report
    uv run python research/scripts/bench_coding.py report    # rebuild the report from the cells

Needs an Ollama server that holds the models, except for `report`.

Environment, all optional:
    BENCH_STRONG       the control model (default qwen3-coder:480b-cloud)
    BENCH_WEAK         comma-separated weak models (default llama3:8b,qwen2.5:7b-instruct)
    BENCH_TRIALS       trials per arm and problem (default 10)
    BENCH_CONCURRENCY  cells run at once (default 8)
    BENCH_MARGIN       equivalence margin (default 0.10); `report` uses the recorded margin
    BENCH_LIMIT        use only the first N problems (default all)
    BENCH_RUN_TIMEOUT  seconds allowed per cell (default 240)
    BENCH_CELLS        cells file (default process/runs/benches/coding/coding_cells.jsonl)
    BENCH_SCRATCH      folder for new run records (default /tmp)
    BENCH_SALVAGE      folder of finished records to grade again without model calls
    OLLAMA_BASE_URL    the Ollama server (default http://localhost:11434)
"""

from __future__ import annotations

import asyncio
import hashlib
import json
import os
import sys
import time
from collections.abc import Iterable, Mapping, Sequence
from pathlib import Path
from typing import Any

from msgspec import Struct

from research.assay.cells import write_report_file
from research.assay.coding import CodingProblem, coding_suite
from research.assay.coding_problems import coding_problem_bank
from research.assay.preregistration import fingerprint
from research.assay.report import ArmReport, Report
from research.assay.run import CellOutcome, PerCellBudget, run_suite_with_salvage
from research.assay.statistics import equivalence_power_floor
from research.scripts.utils import append_row, foreign_fingerprints, pace, rows_by_cell
from substrate_assays.assay_format import CellSource, read_rows


class Settings(Struct, frozen=True):
    strong_model: str
    weak_models: list[str]
    trials: int
    concurrency: int
    margin: float
    limit: int | None
    run_timeout: float
    cells: Path
    scratch: Path
    salvage: Path | None

    @classmethod
    def from_environment(cls, environment: Mapping[str, str]) -> Settings:
        limit, salvage = environment.get("BENCH_LIMIT"), environment.get("BENCH_SALVAGE")
        return cls(
            strong_model=environment.get("BENCH_STRONG", "qwen3-coder:480b-cloud"),
            weak_models=environment.get("BENCH_WEAK", "llama3:8b,qwen2.5:7b-instruct").split(","),
            trials=int(environment.get("BENCH_TRIALS", "10")),
            concurrency=int(environment.get("BENCH_CONCURRENCY", "8")),
            margin=float(environment.get("BENCH_MARGIN", "0.10")),
            limit=int(limit) if limit else None,
            run_timeout=float(environment.get("BENCH_RUN_TIMEOUT", "240")),
            cells=Path(
                environment.get("BENCH_CELLS", "process/runs/benches/coding/coding_cells.jsonl")
            ),
            scratch=Path(environment.get("BENCH_SCRATCH", "/tmp")),
            salvage=Path(salvage) if salvage else None,
        )


def main() -> None:
    settings = Settings.from_environment(os.environ)
    if sys.argv[1:2] != ["report"]:
        asyncio.run(_run(settings))
    _print_report(settings.cells, os.environ.get("BENCH_MARGIN"))


async def _run(settings: Settings) -> None:
    problems = coding_problem_bank()[: settings.limit]
    suite = coding_suite(
        problems,
        strong_model=settings.strong_model,
        weak_models=settings.weak_models,
        equivalence_margin=settings.margin,
        pass_k=1,
    )
    configuration = _configuration(settings, problems)
    marks = {"config_fp": fingerprint(configuration), "run_id": f"run-{int(time.time())}"}
    settings.cells.parent.mkdir(parents=True, exist_ok=True)
    done = rows_by_cell(settings.cells)
    _refuse_a_mix(done.values(), marks["config_fp"], settings.cells)
    settings.cells.with_suffix(".meta.json").write_text(
        json.dumps({**marks, **configuration}, indent=2)
    )
    total = len(suite.arms) * len(suite.cases) * settings.trials
    wanted = sum(
        (arm.name, case.case_id, trial) not in done
        for arm in suite.arms
        for case in suite.cases
        for trial in range(settings.trials)
    )
    print(
        f"firewalled coding A/B: {len(suite.cases)} problems x {len(suite.arms)} arms x "
        f"{settings.trials} trials = {total} cells; {len(done)} already done, {wanted} to go "
        f"(concurrency={settings.concurrency}, margin=±{settings.margin}, "
        f"salvage={'on' if settings.salvage else 'off'})",
        flush=True,
    )
    budget = PerCellBudget(time_s=settings.run_timeout, reason="BENCH_RUN_TIMEOUT")
    started = time.monotonic()
    written = 0

    async def keep(outcome: CellOutcome) -> None:
        nonlocal written
        await asyncio.to_thread(append_row, settings.cells, _row(outcome, marks))
        written += 1
        if written % 25 == 0 or written == wanted:
            _print_progress(written, wanted, time.monotonic() - started)

    records = settings.scratch / f"bench_{int(time.time())}"
    records.mkdir(parents=True, exist_ok=True)
    await run_suite_with_salvage(
        suite,
        records,
        trials=settings.trials,
        concurrency=settings.concurrency,
        salvage_dir=settings.salvage,
        is_salvageable=lambda root: (root / "manifest.json").exists(),
        budget_for_cell=lambda _arm, _case: budget,
        classify_exception=lambda error: (type(error).__name__, False),
        on_outcome=keep,
        skip=lambda arm, case, trial: (arm.name, case.case_id, trial) in done,
    )


def _configuration(settings: Settings, problems: Sequence[CodingProblem]) -> dict[str, object]:
    problem_ids = sorted(problem.problem_id for problem in problems)
    return {
        "strong_model": settings.strong_model,
        "weak_models": settings.weak_models,
        "trials": settings.trials,
        "margin": settings.margin,
        "pass_k": 1,
        "run_timeout": settings.run_timeout,
        "n_problems": len(problem_ids),
        "problem_ids_sha": hashlib.sha256("\n".join(problem_ids).encode()).hexdigest()[:12],
    }


def _refuse_a_mix(rows: Iterable[Mapping[str, Any]], current: str, cells: Path) -> None:
    foreign = foreign_fingerprints(rows, current)
    if foreign:
        raise SystemExit(
            f"{cells} holds cells from config(s) {foreign}, current is {current}. "
            "Use a fresh BENCH_CELLS (or delete it) — refusing to mix configs in one file."
        )


def _row(outcome: CellOutcome, marks: Mapping[str, str]) -> dict[str, object]:
    usage = outcome.usage if outcome.source is CellSource.RUN else None
    return {
        "arm": outcome.arm.name,
        "role": outcome.arm.role,
        "case_id": outcome.case.case_id,
        "trial": outcome.trial,
        "passed": outcome.result is not None and outcome.result.passed,
        "source": outcome.source.value,
        "elapsed_ms": outcome.elapsed_ms if usage else None,
        "root": outcome.root,
        **marks,
        "prompt_tokens": usage.prompt_tokens if usage else None,
        "completion_tokens": usage.completion_tokens if usage else None,
        "inference_ms": usage.inference_ms if usage else None,
        "model_calls": usage.model_calls if usage else None,
        "estimated": usage.estimated if usage else False,
    }


def _print_progress(written: int, wanted: int, elapsed_seconds: float) -> None:
    per_minute, minutes_left = pace(written, wanted, elapsed_seconds)
    print(
        f"  ... {written}/{wanted}  ({per_minute:.0f}/min, ~{minutes_left:.1f} min left)",
        flush=True,
    )


def _print_report(cells: Path, asked_margin: str | None) -> None:
    if not cells.exists():
        print(f"no cells file at {cells}")
        return
    report, meta = write_report_file(cells)
    margin = float(meta.get("margin", 0.1))
    floor = equivalence_power_floor(margin)
    if asked_margin is not None and abs(float(asked_margin) - margin) > 1e-9:
        print(
            f"  NOTE: BENCH_MARGIN={asked_margin} IGNORED — the report uses the run's RECORDED "
            f"margin ±{margin}. A post-hoc margin is not allowed; re-margining is a NEW "
            "pre-registered run."
        )
    print(
        f"\n=== {report.suite}  control={report.control_arm}  margin=±{margin} (recorded)  "
        f"equivalence needs >= {floor} problems at this margin ==="
    )
    print(_cells_line(read_rows(cells), report))
    print(_provenance_line(str(meta.get("_provenance", "unverified"))))
    for arm in report.arms:
        print(_arm_line(arm, is_control=arm.arm == report.control_arm))
    print(
        f"\nverdicts: superior/inferior = a real difference beyond ±{margin}; equivalent = a real "
        f"tie (only with >= {floor} problems at this margin); underpowered = looks tied but too "
        "few problems to claim it; inconclusive = can't tell. An incomplete arm gets NO verdict."
    )


def _cells_line(rows: Sequence[Mapping[str, Any]], report: Report) -> str:
    sources = [row.get("source") for row in rows]
    n_failed = sources.count(CellSource.ERROR) + sources.count("fail")
    trials = max((int(row["trial"]) + 1 for row in rows), default=0)
    return (
        f"cells: {len(rows)} ({sources.count(CellSource.RUN)} run, "
        f"{sources.count(CellSource.SALVAGE)} salvaged, {n_failed} failed)  "
        f"control-ran: {report.control_check.state}  trials={trials}"
    )


def _provenance_line(provenance: str) -> str:
    if provenance == "tampered":
        return (
            "  ** PROVENANCE TAMPERED — the recorded config (margin/models) does NOT match its "
            "fingerprint or the cells. The verdict below is NOT trustworthy. **"
        )
    if provenance == "verified":
        return "  provenance: verified  (config cryptographically anchored to the cells)"
    return f"  provenance: {provenance}  (unanchored — a pre-fingerprint run)"


def _arm_line(arm: ArmReport, *, is_control: bool) -> str:
    calls = f"calls={arm.model_calls}" if arm.model_calls else "calls=—"
    line = (
        f"  {arm.arm:22s} reliable {arm.passes}/{arm.n_cases}={arm.pass_rate:.3f}  "
        f"per-trial={arm.pass_at_1:.3f}  flake={arm.pass_at_1 - arm.pass_rate:+.3f}  {calls}"
    )
    if is_control:
        return line
    if not arm.complete:
        return f"{line}  | INCOMPLETE — no verdict (did not grade every problem)"
    if arm.delta_vs_control is None:
        return line
    mcnemar = "" if arm.p_value is None else f"(McNemar p={arm.p_value:.3f})"
    return (
        f"{line}  | Δreliable={arm.delta_vs_control:+.3f}{mcnemar}"
        f"  | Δpass@1={arm.delta_pass_k:+.3f} CI=[{arm.ci_low:+.3f},{arm.ci_high:+.3f}]"
        f" verdict={arm.equivalence} fdr={arm.fdr_significant}"
    )


if __name__ == "__main__":
    main()
