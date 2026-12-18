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
from pathlib import Path
from typing import Any

import msgspec
from datasets import load_dataset

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from research.assay.cells import write_report_file  # noqa: E402
from substrate.evaluation.assay_format import Verdict  # noqa: E402
from research.assay.preregistration import (  # noqa: E402
    fingerprint as _fingerprint_shared,
)
from research.assay.preregistration import (  # noqa: E402
    guard as preregistration_guard,
)
from research.assay.run import (  # noqa: E402
    CellOutcome,
    PerCellBudget,
    run_suite_with_salvage,
)
from research.assay.suite import Arm, Case, Suite  # noqa: E402
from research.swebench.batch_grade import batch_grade_from_records  # noqa: E402
from research.swebench.harness import timeout_for_instance  # noqa: E402
from research.swebench.oracles import SwebenchExtractOnlyOracle  # noqa: E402
from research.swebench.predictions import DEFAULT_MODEL_NAME  # noqa: E402
from research.swebench.suite import (  # noqa: E402
    prepare_swebench_case,
    swebench_solve_and_grade_suite,
    swebench_suite,
)

from research.swebench.confirmatory import (  # noqa: E402
    build_arms_for_mode,
    classify_cell_error,
    interleave_by_repo,
    preflight_models,
    shape_row,
    write_cases_sidecar,
)

MODELS = os.environ.get("SWEBENCH_MODELS", "llama3.2:1b").split(",")
N = int(os.environ.get("SWEBENCH_N", "3"))
LIMIT = int(os.environ.get("SWEBENCH_LIMIT", "3"))
TRIALS = int(os.environ.get("SWEBENCH_TRIALS", "1"))
CONCURRENCY = int(os.environ.get("SWEBENCH_CONCURRENCY", "8"))
ROLE = os.environ.get("SWEBENCH_ROLE", "full")
ARM_NAME = os.environ.get("SWEBENCH_ARM_NAME", "swebench_solver")
CELLS = Path(os.environ.get("SWEBENCH_CELLS", "process/runs/assays/smoke/swebench_cells.jsonl"))
SCRATCH = Path(os.environ.get("SWEBENCH_SCRATCH", "process/runs/assays/smoke/records"))
DATASET = os.environ.get("SWEBENCH_DATASET", "princeton-nlp/SWE-bench_Verified")
SPLIT = os.environ.get("SWEBENCH_SPLIT", "test")
MARGIN = float(os.environ.get("SWEBENCH_MARGIN", "0.10"))
CONTROL = os.environ.get("SWEBENCH_CONTROL", ARM_NAME)
RUN_TIMEOUT = float(os.environ.get("SWEBENCH_RUN_TIMEOUT", "1800"))
SALVAGE = os.environ.get("SWEBENCH_SALVAGE", "")
PREG = os.environ.get("SWEBENCH_PREG", "")
ARMS_MODE = os.environ.get("SWEBENCH_ARMS", "solver")
ENSEMBLE = [m.strip() for m in os.environ.get("SWEBENCH_ENSEMBLE", "").split(",") if m.strip()]
K_CALLS = int(os.environ.get("SWEBENCH_K", "0"))
REPRO_K = int(os.environ.get("SWEBENCH_REPRO_K", "1"))
SKIP_BASE_PYTEST = (
    os.environ.get("SWEBENCH_SKIP_BASE_PYTEST", "1" if "Verified" in DATASET else "0") == "1"
)
BATCH_GRADE = os.environ.get("SWEBENCH_BATCH_GRADE", "0") == "1"
PREPULL_IMAGES = os.environ.get("SWEBENCH_PREPULL_IMAGES", "1") == "1"

_RUN_ID = ""
_CONFIG_FP = ""
_fingerprint = _fingerprint_shared


def _config() -> dict[str, object]:
    return {
        "models": MODELS,
        "n": N,
        "limit": LIMIT,
        "trials": TRIALS,
        "role": ROLE,
        "arm_name": ARM_NAME,
        "dataset": DATASET,
        "split": SPLIT,
        "margin": MARGIN,
        "control_arm": CONTROL,
        "run_timeout": RUN_TIMEOUT,
        "skip_base_pytest": SKIP_BASE_PYTEST,
        "batch_grade": BATCH_GRADE,
        "assay_kind": "swebench",
    }


def _load_rows() -> dict[tuple[str, str, int], dict[str, object]]:
    rows: dict[tuple[str, str, int], dict[str, object]] = {}
    if CELLS.exists():
        for line in CELLS.read_text().splitlines():
            if line.strip():
                r = json.loads(line)
                rows[(str(r["arm"]), str(r["case_id"]), int(r["trial"]))] = r
    return rows


def _print_report() -> int:
    if not CELLS.exists():
        print(f"no cells at {CELLS}", flush=True)
        return 64
    report, meta = write_report_file(CELLS)
    print(
        json.dumps(
            {"report": msgspec.to_builtins(report), "meta": meta},
            indent=2,
            default=str,
            sort_keys=True,
        ),
        flush=True,
    )
    return 0


def _emit_stderr_event(boundary: str, kind: str, payload: dict[str, Any]) -> None:
    line = json.dumps(
        {"t": time.time(), "kind": kind, "boundary": boundary, "payload": payload},
        sort_keys=True,
        separators=(",", ":"),
    )
    print(line, file=sys.stderr, flush=True)


async def _prepull_images(ds: list[dict[str, Any]]) -> None:
    from research.swebench.solver.docker_test_runner import instance_image

    unique_images = sorted({instance_image(inst["instance_id"]) for inst in ds})
    print(f"pre-pulling {len(unique_images)} unique instance images...", flush=True)
    pull_sem = asyncio.Semaphore(min(CONCURRENCY, 4))

    async def _pull(image: str) -> str:
        started = time.monotonic()
        _emit_stderr_event("image_pull", "ImageRequested", {"image": image})
        async with pull_sem:
            p = await asyncio.to_thread(
                subprocess.run,
                ["docker", "pull", "--platform", "linux/amd64", image],
                capture_output=True,
                text=True,
                timeout=1800,
            )
        wall_ms = int((time.monotonic() - started) * 1000)
        if p.returncode == 0:
            _emit_stderr_event("image_pull", "ImagePulled", {"image": image, "wall_ms": wall_ms})
        else:
            _emit_stderr_event(
                "image_pull",
                "ImageMissing",
                {
                    "image": image,
                    "wall_ms": wall_ms,
                    "returncode": p.returncode,
                    "stderr_tail": (p.stderr or "")[-400:],
                },
            )
        return f"  {image}: rc={p.returncode}"

    pulls = await asyncio.gather(*(_pull(img) for img in unique_images), return_exceptions=True)
    for pr in pulls:
        print(pr if not isinstance(pr, BaseException) else f"  pull error: {pr!r}", flush=True)


async def _run() -> int:
    global _CONFIG_FP, _RUN_ID
    _RUN_ID = f"run-{int(time.time())}"

    arms, params_by_arm, control = build_arms_for_mode(
        models=MODELS,
        arms_mode=ARMS_MODE,
        arm_name=ARM_NAME,
        role=ROLE,
        draft_count=N,
        ensemble=ENSEMBLE,
        matched_compute_calls=K_CALLS,
        reproduction_count=REPRO_K,
        scratch=SCRATCH,
        dataset=DATASET,
        control_arm=CONTROL,
    )
    cfg = _config()
    cfg["arms_mode"] = ARMS_MODE
    cfg["ensemble"] = ENSEMBLE
    cfg["k_calls"] = K_CALLS
    cfg["control_arm"] = control
    if PREG:
        pre = preregistration_guard(PREG, arms, params_by_arm=params_by_arm)
        cfg["preregistration"] = {"path": pre.path, "arms_hash": pre.arms_hash}
        cfg["comparator"] = dict(pre.comparator)
        cfg["graded_rate_floor"] = pre.graded_rate_floor
        print(
            f"pre-registration verified: {pre.path} arms_hash={pre.arms_hash} "
            f"comparator={pre.comparator['source']}={pre.comparator['resolve_rate']} "
            f"graded_rate_floor={pre.graded_rate_floor}",
            flush=True,
        )
    print(
        f"arms_mode={ARMS_MODE} arms=[{', '.join(a.name for a in arms)}] control={control}",
        flush=True,
    )

    preflight_models(list(MODELS) + [m for m in ENSEMBLE if m not in MODELS])

    _CONFIG_FP = _fingerprint(cfg)
    CELLS.parent.mkdir(parents=True, exist_ok=True)
    SCRATCH.mkdir(parents=True, exist_ok=True)
    done = _load_rows()

    foreign = {str(r.get("config_fp")) for r in done.values() if r.get("config_fp")} - {_CONFIG_FP}
    if foreign:
        raise SystemExit(
            f"{CELLS} holds cells from config(s) {foreign}, current is {_CONFIG_FP}. "
            "Use a fresh SWEBENCH_CELLS (or delete it) — refusing to mix configs."
        )

    (CELLS.parent / f"{CELLS.stem}.meta.json").write_text(
        json.dumps({"config_fp": _CONFIG_FP, "run_id": _RUN_ID, **cfg}, indent=2, sort_keys=True)
    )

    ds = list(load_dataset(DATASET, split=SPLIT))
    instance_ids_env = os.environ.get("SWEBENCH_INSTANCE_IDS", "").strip()
    if instance_ids_env:
        wanted = {s.strip() for s in instance_ids_env.split(",") if s.strip()}
        ds = [inst for inst in ds if str(inst["instance_id"]) in wanted]
    if LIMIT:
        ds = ds[:LIMIT]
    ds = interleave_by_repo(ds)
    print(f"loaded {len(ds)} instances from {DATASET}:{SPLIT}", flush=True)

    if PREPULL_IMAGES:
        await _prepull_images(ds)

    print(
        f"preparing {len(ds)} cases at CONCURRENCY={CONCURRENCY} "
        f"(skip_base_pytest={SKIP_BASE_PYTEST})...",
        flush=True,
    )
    prep_sem = asyncio.Semaphore(CONCURRENCY)
    prep_progress = {"done": 0}
    prep_lock = asyncio.Lock()

    async def _prep_one(inst: dict[str, Any]) -> tuple[Case, dict[str, object]]:
        async with prep_sem:
            case = await asyncio.to_thread(
                prepare_swebench_case, inst, skip_base_pytest=SKIP_BASE_PYTEST
            )
            async with prep_lock:
                prep_progress["done"] += 1
                if prep_progress["done"] % 20 == 0 or prep_progress["done"] == len(ds):
                    print(f"[{prep_progress['done']}/{len(ds)}] prepared", flush=True)
            return case, inst

    prepped = await asyncio.gather(*(_prep_one(inst) for inst in ds))
    cases: list[tuple[Case, dict[str, object]]] = list(prepped)
    print(f"prepared {len(cases)} cases", flush=True)

    write_cases_sidecar(cases, CELLS)

    case_list = [c for c, _ in cases]
    if ARMS_MODE == "solve_and_grade":
        suite: Suite = swebench_solve_and_grade_suite(
            cases=case_list,
            arms=arms,
            control_arm=control,
            equivalence_margin=MARGIN,
            pass_k=1,
        )
    else:
        suite = swebench_suite(
            cases=case_list,
            arms=arms,
            report_root=str(SCRATCH / "grade"),
            dataset_name=DATASET,
            control_arm=control,
            equivalence_margin=MARGIN,
            pass_k=1,
        )
        if BATCH_GRADE:
            from dataclasses import replace as _dc_replace

            suite = _dc_replace(suite, oracle=SwebenchExtractOnlyOracle())
            print(
                f"BATCH_GRADE=1: oracle deferred; batch grade fires post-sweep, "
                f"max_workers={CONCURRENCY}",
                flush=True,
            )

    def _instance_id(case: Case) -> str:
        if isinstance(case.ground_truth, dict):
            return str(case.ground_truth.get("instance_id", case.case_id))
        return case.case_id

    def _budget_for_cell(_arm: Arm, case: Case) -> PerCellBudget:
        t = min(RUN_TIMEOUT, float(timeout_for_instance(_instance_id(case))))
        return PerCellBudget(time_s=t, reason="per-repo table capped by SWEBENCH_RUN_TIMEOUT")

    total_cells = len(arms) * len(cases) * TRIALS
    todo_count = total_cells - sum(
        1 for a in arms for c, _ in cases for t in range(TRIALS) if (a.name, c.case_id, t) in done
    )
    print(
        f"todo: {todo_count} of {total_cells} cells across {len(arms)} arm(s) "
        f"(already done: {len(done)}; concurrency={CONCURRENCY}, timeout={RUN_TIMEOUT}s, "
        f"salvage={'on' if SALVAGE else 'off'})",
        flush=True,
    )

    started = time.monotonic()
    write_lock = asyncio.Lock()
    progress = {"n": 0}

    async def _append_row(outcome: CellOutcome) -> None:
        row = shape_row(outcome, _CONFIG_FP, _RUN_ID)
        async with write_lock:
            with CELLS.open("a") as fh:
                fh.write(json.dumps(row) + "\n")
            progress["n"] += 1
            if progress["n"] % 5 == 0 or progress["n"] == todo_count:
                rate = progress["n"] / max(1e-9, time.monotonic() - started)
                eta = (todo_count - progress["n"]) / max(1e-9, rate)
                print(
                    f"  {progress['n']}/{todo_count}  ({rate * 60:.1f}/min, "
                    f"~{eta / 60:.1f} min left)",
                    flush=True,
                )

    def _skip(arm: Arm, case: Case, trial: int) -> bool:
        return (arm.name, case.case_id, trial) in done

    await run_suite_with_salvage(
        suite,
        SCRATCH,
        trials=TRIALS,
        concurrency=CONCURRENCY,
        salvage_dir=Path(SALVAGE) if SALVAGE else None,
        budget_for_cell=_budget_for_cell,
        classify_exception=classify_cell_error,
        on_outcome=_append_row,
        skip=_skip,
    )

    elapsed = int(time.monotonic() - started)
    print(
        f"\nsweep done: {progress['n']} new cells, {elapsed}s this session, config_fp={_CONFIG_FP}",
        flush=True,
    )

    if BATCH_GRADE:
        print("BATCH_GRADE: reading records + firing one harness call...", flush=True)
        instances_by_case_id = {case.case_id: inst for case, inst in cases}
        grade_start = time.monotonic()
        resolved_by_cell = await asyncio.to_thread(
            batch_grade_from_records,
            SCRATCH,
            instances_by_case_id,
            report_dir=SCRATCH / "grade",
            dataset_name=DATASET,
            model_name=DEFAULT_MODEL_NAME,
            run_id=f"batch-{_RUN_ID}",
            max_workers=CONCURRENCY,
            timeout=int(RUN_TIMEOUT),
        )
        grade_elapsed = int(time.monotonic() - grade_start)
        print(
            f"BATCH_GRADE: graded {len(resolved_by_cell)} cells "
            f"({sum(resolved_by_cell.values())} resolved) in {grade_elapsed}s",
            flush=True,
        )
        updated_rows: list[dict[str, object]] = []
        for line in CELLS.read_text().splitlines():
            if not line.strip():
                continue
            row = json.loads(line)
            cell_name = f"{row['arm']}__{row['case_id']}__t{row['trial']}"
            if cell_name in resolved_by_cell:
                resolved = resolved_by_cell[cell_name]
                v = Verdict.PASS if resolved else Verdict.FAIL
                row["verdict"] = v.value
                row["passed"] = resolved
                row["reason"] = ""
                row["detail"] = f"swebench resolved={resolved} for {row['case_id']} (batch)"
            updated_rows.append(row)
        CELLS.write_text("\n".join(json.dumps(r) for r in updated_rows) + "\n")
        print(f"cells rewritten with batch grades: {CELLS}", flush=True)

    print(f"cells: {CELLS}", flush=True)
    print(
        "run `uv run python research/scripts/assay_swebench_confirmatory.py report` for the Report",
        flush=True,
    )
    return 0


def main() -> int:
    if len(sys.argv) > 1 and sys.argv[1] == "report":
        return _print_report()
    return asyncio.run(_run())


if __name__ == "__main__":
    sys.exit(main())
