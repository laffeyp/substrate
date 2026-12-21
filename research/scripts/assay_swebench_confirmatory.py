# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Runs the confirmatory SWE-bench assay over a dataset, or rebuilds its report from the cells.

Usage:
    uv run python research/scripts/assay_swebench_confirmatory.py           # run or continue
    uv run python research/scripts/assay_swebench_confirmatory.py report    # rebuild the report

Needs the `swebench` extra, and for a run git, Docker and an Ollama server.

Environment, all optional unless a line says otherwise:
    SWEBENCH_MODELS        comma-separated models (default llama3.2:1b)
    SWEBENCH_N             drafts per case (default 3)
    SWEBENCH_LIMIT         instances to take, 0 for all (default 3)
    SWEBENCH_INSTANCE_IDS  comma-separated instances to keep, before the limit (default all)
    SWEBENCH_TRIALS        trials per arm and case (default 1)
    SWEBENCH_CONCURRENCY   cells run at once (default 8)
    SWEBENCH_ARMS          solver, pass1, matrix or solve_and_grade (default solver)
    SWEBENCH_ROLE          the solver arm's role: baseline, ablation, placebo or full (default
                           full)
    SWEBENCH_ARM_NAME      the solver arm's name (default swebench_solver)
    SWEBENCH_ENSEMBLE      comma-separated ensemble models; required unless ARMS is solver
    SWEBENCH_K             matched-compute drafts; required by matrix and solve_and_grade
    SWEBENCH_TOOL_STEPS    steps of the container arm (default 8)
    SWEBENCH_REPRO_K       accepted, and changes nothing today
    SWEBENCH_CONTROL       the control arm (default: the arm name for solver,
                           single_draft_baseline for matrix and solve_and_grade); pass1
                           ignores it and uses its only arm
    SWEBENCH_MARGIN        equivalence margin (default 0.10)
    SWEBENCH_PREG          pre-registration file the arms must match (default none)
    SWEBENCH_DATASET       dataset (default princeton-nlp/SWE-bench_Verified)
    SWEBENCH_SPLIT         split (default test)
    SWEBENCH_CELLS         cells file (default process/runs/assays/smoke/swebench_cells.jsonl)
    SWEBENCH_SCRATCH       folder of run records (default process/runs/assays/smoke/records)
    SWEBENCH_SALVAGE       folder of finished records to grade again without model calls
    SWEBENCH_RUN_TIMEOUT   most seconds per cell (default 1800); a repository's lower limit in
                           research/swebench/swebench_timeouts.json wins
    SWEBENCH_SKIP_BASE_PYTEST      1 skips the base test run (default 1 for a Verified dataset)
    SWEBENCH_PREPULL_IMAGES        1 pulls every image first (default 1)
    SWEBENCH_BATCH_GRADE           1 grades, in one call after the run, every cell whose record
                                   in SWEBENCH_SCRATCH has a patch, and writes those verdicts
                                   over the cells (default 0); a salvaged cell's record stays in
                                   SWEBENCH_SALVAGE and is not graded; with solve_and_grade the
                                   cells are graded twice
    SWEBENCH_SKIP_MODEL_PREFLIGHT  1 skips the check that each model answers (default 0); the
                                   check always asks 127.0.0.1:11434
    SWEBENCH_OLLAMA_TIER   rate limits to keep to: local, free, pro or max (default local)
    OLLAMA_BASE_URL        the Ollama server (default http://localhost:11434)
"""

from __future__ import annotations

import asyncio
import json
import os
import subprocess
import sys
import time
from collections.abc import Mapping, Sequence
from dataclasses import replace
from pathlib import Path
from typing import Any

import msgspec
from datasets import load_dataset

from research.assay.cells import write_report_file
from research.assay.preregistration import fingerprint, guard
from research.assay.run import (
    CellOutcome,
    PerCellBudget,
    cell_name,
    first_failure,
    run_suite_with_salvage,
)
from research.assay.suite import Arm, Case, Suite
from research.scripts.utils import (
    Instance,
    append_row,
    foreign_fingerprints,
    pace,
    rows_by_cell,
)
from research.swebench.batch_grade import batch_grade_from_records
from research.swebench.confirmatory import (
    build_arms_for_mode,
    classify_cell_error,
    interleave_by_repo,
    preflight_models,
    shape_row,
    write_cases_sidecar,
)
from research.swebench.harness import timeout_for_instance
from research.swebench.oracles import SwebenchExtractOnlyOracle
from research.swebench.predictions import DEFAULT_MODEL_NAME
from research.swebench.solver.docker_test_runner import instance_image
from research.swebench.suite import (
    prepare_swebench_case,
    swebench_solve_and_grade_suite,
    swebench_suite,
)
from substrate_assays.assay_format import SWEBENCH_ASSAY_KIND, Verdict, read_rows

type PreparedCase = tuple[Case, Instance]


class Settings(msgspec.Struct, frozen=True):
    models: list[str]
    draft_count: int
    limit: int
    instance_ids: frozenset[str] | None
    trials: int
    concurrency: int
    arms_mode: str
    role: str
    arm_name: str
    ensemble: list[str]
    matched_compute_calls: int
    reproduction_count: int
    control_arm: str
    margin: float
    preregistration: str
    dataset: str
    split: str
    cells: Path
    scratch: Path
    salvage: Path | None
    run_timeout: float
    is_base_pytest_skipped: bool
    is_batch_graded: bool
    is_image_pulled_first: bool

    @classmethod
    def from_environment(cls, environment: Mapping[str, str]) -> Settings:
        def text(name: str, default: str) -> str:
            return environment.get(f"SWEBENCH_{name}", default)

        dataset = text("DATASET", "princeton-nlp/SWE-bench_Verified")
        arm_name = text("ARM_NAME", "swebench_solver")
        salvage = text("SALVAGE", "")
        asked = text("INSTANCE_IDS", "").strip()
        return cls(
            models=text("MODELS", "llama3.2:1b").split(","),
            draft_count=int(text("N", "3")),
            limit=int(text("LIMIT", "3")),
            instance_ids=frozenset(_names(asked)) if asked else None,
            trials=int(text("TRIALS", "1")),
            concurrency=int(text("CONCURRENCY", "8")),
            arms_mode=text("ARMS", "solver"),
            role=text("ROLE", "full"),
            arm_name=arm_name,
            ensemble=_names(text("ENSEMBLE", "")),
            matched_compute_calls=int(text("K", "0")),
            reproduction_count=int(text("REPRO_K", "1")),
            control_arm=text("CONTROL", arm_name),
            margin=float(text("MARGIN", "0.10")),
            preregistration=text("PREG", ""),
            dataset=dataset,
            split=text("SPLIT", "test"),
            cells=Path(text("CELLS", "process/runs/assays/smoke/swebench_cells.jsonl")),
            scratch=Path(text("SCRATCH", "process/runs/assays/smoke/records")),
            salvage=Path(salvage) if salvage else None,
            run_timeout=float(text("RUN_TIMEOUT", "1800")),
            is_base_pytest_skipped=text("SKIP_BASE_PYTEST", "1" if "Verified" in dataset else "0")
            == "1",
            is_batch_graded=text("BATCH_GRADE", "0") == "1",
            is_image_pulled_first=text("PREPULL_IMAGES", "1") == "1",
        )


def _names(listed: str) -> list[str]:
    return [name.strip() for name in listed.split(",") if name.strip()]


def main() -> int:
    settings = Settings.from_environment(os.environ)
    if sys.argv[1:2] == ["report"]:
        return _print_report(settings.cells)
    return asyncio.run(_run(settings))


def _print_report(cells: Path) -> int:
    if not cells.exists():
        print(f"no cells at {cells}", flush=True)
        return 64
    report, meta = write_report_file(cells)
    written = {"report": msgspec.to_builtins(report), "meta": meta}
    print(json.dumps(written, indent=2, default=str, sort_keys=True), flush=True)
    return 0


async def _run(settings: Settings) -> int:
    run_id = f"run-{int(time.time())}"
    arms, configuration = _registered_arms(settings)
    control = str(configuration["control_arm"])
    preflight_models(
        [*settings.models, *(m for m in settings.ensemble if m not in settings.models)]
    )
    config_fp = fingerprint(configuration)
    done = _continued_rows(settings, config_fp)
    settings.cells.with_suffix(".meta.json").write_text(
        json.dumps(
            {"config_fp": config_fp, "run_id": run_id, **configuration}, indent=2, sort_keys=True
        )
    )

    instances = select_instances(settings)
    if settings.is_image_pulled_first:
        await prepull_images(instances, settings.concurrency)
    cases = await prepare_cases(instances, settings)
    write_cases_sidecar(cases, settings.cells)
    suite = _suite([case for case, _ in cases], arms, control, settings)
    await _sweep(suite, done, settings, config_fp=config_fp, run_id=run_id)
    if settings.is_batch_graded:
        await _grade_as_one_batch(cases, settings, run_id)
    print(f"cells: {settings.cells}", flush=True)
    print(
        "run `uv run python research/scripts/assay_swebench_confirmatory.py report` for the Report",
        flush=True,
    )
    return 0


def _registered_arms(settings: Settings) -> tuple[list[Arm], dict[str, object]]:
    arms, params_by_arm, control = build_arms_for_mode(
        models=settings.models,
        arms_mode=settings.arms_mode,
        arm_name=settings.arm_name,
        role=settings.role,
        draft_count=settings.draft_count,
        ensemble=settings.ensemble,
        matched_compute_calls=settings.matched_compute_calls,
        reproduction_count=settings.reproduction_count,
        scratch=settings.scratch,
        dataset=settings.dataset,
        control_arm=settings.control_arm,
    )
    configuration = {**_configuration(settings), "control_arm": control}
    if settings.preregistration:
        registered = guard(settings.preregistration, arms, params_by_arm=params_by_arm)
        configuration["preregistration"] = {
            "path": registered.path,
            "arms_hash": registered.arms_hash,
        }
        configuration["comparator"] = registered.comparator
        configuration["graded_rate_floor"] = registered.graded_rate_floor
        print(
            f"pre-registration verified: {registered.path} arms_hash={registered.arms_hash} "
            f"comparator={registered.comparator['source']}="
            f"{registered.comparator['resolve_rate']} "
            f"graded_rate_floor={registered.graded_rate_floor}",
            flush=True,
        )
    names = ", ".join(arm.name for arm in arms)
    print(f"arms_mode={settings.arms_mode} arms=[{names}] control={control}", flush=True)
    return arms, configuration


def _configuration(settings: Settings) -> dict[str, object]:
    return {
        "models": settings.models,
        "n": settings.draft_count,
        "limit": settings.limit,
        "trials": settings.trials,
        "role": settings.role,
        "arm_name": settings.arm_name,
        "dataset": settings.dataset,
        "split": settings.split,
        "margin": settings.margin,
        "run_timeout": settings.run_timeout,
        "skip_base_pytest": settings.is_base_pytest_skipped,
        "batch_grade": settings.is_batch_graded,
        "assay_kind": SWEBENCH_ASSAY_KIND,
        "arms_mode": settings.arms_mode,
        "ensemble": settings.ensemble,
        "k_calls": settings.matched_compute_calls,
    }


def _continued_rows(
    settings: Settings, config_fp: str
) -> dict[tuple[str, str, int], dict[str, Any]]:
    settings.cells.parent.mkdir(parents=True, exist_ok=True)
    settings.scratch.mkdir(parents=True, exist_ok=True)
    done = rows_by_cell(settings.cells)
    foreign = foreign_fingerprints(done.values(), config_fp)
    if foreign:
        raise SystemExit(
            f"{settings.cells} holds cells from config(s) {foreign}, current is {config_fp}. "
            "Use a fresh SWEBENCH_CELLS (or delete it) — refusing to mix configs."
        )
    return done


def select_instances(settings: Settings) -> list[Instance]:
    instances = [
        instance
        for instance in load_dataset(settings.dataset, split=settings.split)
        if settings.instance_ids is None or str(instance["instance_id"]) in settings.instance_ids
    ]
    taken = interleave_by_repo(instances[: settings.limit or None])
    print(f"loaded {len(taken)} instances from {settings.dataset}:{settings.split}", flush=True)
    return taken


async def prepull_images(instances: Sequence[Instance], concurrency: int) -> None:
    images = sorted({instance_image(instance["instance_id"]) for instance in instances})
    print(f"pre-pulling {len(images)} unique instance images...", flush=True)
    gate = asyncio.Semaphore(min(concurrency, 4))

    async def pull(image: str) -> str:
        requested = time.monotonic()
        _emit_stderr_event("image_pull", "ImageRequested", {"image": image})
        try:
            async with gate:
                pulled = await asyncio.to_thread(_docker_pull, image)
        except Exception as error:  # noqa: BLE001 — one image's boundary: a failed pull is told, and the rest go on
            return f"  pull error: {error!r}"
        return _tell_pull(image, pulled, wall_ms=int((time.monotonic() - requested) * 1000))

    async with asyncio.TaskGroup() as group:
        pulls = [group.create_task(pull(image)) for image in images]
    for finished in pulls:
        print(finished.result(), flush=True)


def _docker_pull(image: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["docker", "pull", "--platform", "linux/amd64", image],
        capture_output=True,
        text=True,
        timeout=1800,
    )


def _tell_pull(image: str, pulled: subprocess.CompletedProcess[str], *, wall_ms: int) -> str:
    told: dict[str, object] = {"image": image, "wall_ms": wall_ms}
    if pulled.returncode == 0:
        _emit_stderr_event("image_pull", "ImagePulled", told)
    else:
        told["returncode"] = pulled.returncode
        told["stderr_tail"] = pulled.stderr[-400:]
        _emit_stderr_event("image_pull", "ImageMissing", told)
    return f"  {image}: rc={pulled.returncode}"


def _emit_stderr_event(boundary: str, kind: str, payload: Mapping[str, object]) -> None:
    event = {"t": time.time(), "kind": kind, "boundary": boundary, "payload": payload}
    line = json.dumps(event, sort_keys=True, separators=(",", ":"))
    print(line, file=sys.stderr, flush=True)


async def prepare_cases(instances: Sequence[Instance], settings: Settings) -> list[PreparedCase]:
    print(
        f"preparing {len(instances)} cases at CONCURRENCY={settings.concurrency} "
        f"(skip_base_pytest={settings.is_base_pytest_skipped})...",
        flush=True,
    )
    gate = asyncio.Semaphore(settings.concurrency)
    prepared: dict[int, PreparedCase] = {}

    async def prepare(place: int, instance: Instance) -> None:
        async with gate:
            case = await asyncio.to_thread(
                prepare_swebench_case, instance, skip_base_pytest=settings.is_base_pytest_skipped
            )
        prepared[place] = (case, instance)
        if len(prepared) % 20 == 0 or len(prepared) == len(instances):
            print(f"[{len(prepared)}/{len(instances)}] prepared", flush=True)

    failure = await first_failure(
        prepare(place, instance) for place, instance in enumerate(instances)
    )
    if failure is not None:
        raise failure
    cases = [prepared[place] for place in range(len(instances))]
    print(f"prepared {len(cases)} cases", flush=True)
    return cases


def _suite(
    cases: Sequence[Case], arms: Sequence[Arm], control_arm: str, settings: Settings
) -> Suite:
    if settings.arms_mode == "solve_and_grade":
        return swebench_solve_and_grade_suite(
            cases=cases,
            arms=arms,
            control_arm=control_arm,
            equivalence_margin=settings.margin,
            pass_k=1,
        )
    suite = swebench_suite(
        cases=cases,
        arms=arms,
        report_root=str(settings.scratch / "grade"),
        dataset_name=settings.dataset,
        control_arm=control_arm,
        equivalence_margin=settings.margin,
        pass_k=1,
    )
    if not settings.is_batch_graded:
        return suite
    print(
        f"BATCH_GRADE=1: oracle deferred; batch grade fires post-sweep, "
        f"max_workers={settings.concurrency}",
        flush=True,
    )
    return replace(suite, oracle=SwebenchExtractOnlyOracle())


async def _sweep(
    suite: Suite,
    done: Mapping[tuple[str, str, int], Mapping[str, Any]],
    settings: Settings,
    *,
    config_fp: str,
    run_id: str,
) -> None:
    total = len(suite.arms) * len(suite.cases) * settings.trials
    wanted = sum(
        (arm.name, case.case_id, trial) not in done
        for arm in suite.arms
        for case in suite.cases
        for trial in range(settings.trials)
    )
    print(
        f"todo: {wanted} of {total} cells across {len(suite.arms)} arm(s) "
        f"(already done: {len(done)}; concurrency={settings.concurrency}, "
        f"timeout={settings.run_timeout}s, salvage={'on' if settings.salvage else 'off'})",
        flush=True,
    )
    started = time.monotonic()
    n_written = 0

    async def keep(outcome: CellOutcome) -> None:
        nonlocal n_written
        row = shape_row(outcome, config_fp, run_id)
        await asyncio.to_thread(append_row, settings.cells, row)
        n_written += 1
        if n_written % 5 == 0 or n_written == wanted:
            per_minute, minutes_left = pace(n_written, wanted, time.monotonic() - started)
            print(
                f"  {n_written}/{wanted}  ({per_minute:.1f}/min, ~{minutes_left:.1f} min left)",
                flush=True,
            )

    def _budget_for_cell(_arm: Arm, case: Case) -> PerCellBudget:
        seconds = min(settings.run_timeout, float(timeout_for_instance(_instance_id(case))))
        return PerCellBudget(time_s=seconds, reason="per-repo table capped by SWEBENCH_RUN_TIMEOUT")

    await run_suite_with_salvage(
        suite,
        settings.scratch,
        trials=settings.trials,
        concurrency=settings.concurrency,
        salvage_dir=settings.salvage,
        budget_for_cell=_budget_for_cell,
        classify_exception=classify_cell_error,
        on_outcome=keep,
        skip=lambda arm, case, trial: (arm.name, case.case_id, trial) in done,
    )
    print(
        f"\nsweep done: {n_written} new cells, {int(time.monotonic() - started)}s this session, "
        f"config_fp={config_fp}",
        flush=True,
    )


def _instance_id(case: Case) -> str:
    if isinstance(case.ground_truth, dict):
        return str(case.ground_truth.get("instance_id", case.case_id))
    return case.case_id


async def _grade_as_one_batch(
    cases: Sequence[PreparedCase], settings: Settings, run_id: str
) -> None:
    print("BATCH_GRADE: reading records + firing one harness call...", flush=True)
    started = time.monotonic()
    resolved_by_cell = await asyncio.to_thread(
        batch_grade_from_records,
        settings.scratch,
        {case.case_id: instance for case, instance in cases},
        report_dir=settings.scratch / "grade",
        dataset_name=settings.dataset,
        model_name=DEFAULT_MODEL_NAME,
        run_id=f"batch-{run_id}",
        max_workers=settings.concurrency,
        timeout=int(settings.run_timeout),
    )
    print(
        f"BATCH_GRADE: graded {len(resolved_by_cell)} cells "
        f"({sum(resolved_by_cell.values())} resolved) in {int(time.monotonic() - started)}s",
        flush=True,
    )
    rows = [_regraded(row, resolved_by_cell) for row in read_rows(settings.cells)]
    settings.cells.write_text("\n".join(json.dumps(row) for row in rows) + "\n")
    print(f"cells rewritten with batch grades: {settings.cells}", flush=True)


def _regraded(row: dict[str, Any], resolved_by_cell: Mapping[str, bool]) -> dict[str, Any]:
    name = cell_name(row["arm"], row["case_id"], row["trial"])
    if name not in resolved_by_cell:
        return row
    is_resolved = resolved_by_cell[name]
    return {
        **row,
        "verdict": (Verdict.PASS if is_resolved else Verdict.FAIL).value,
        "passed": is_resolved,
        "reason": "",
        "detail": f"swebench resolved={is_resolved} for {row['case_id']} (batch)",
    }


if __name__ == "__main__":
    sys.exit(main())
