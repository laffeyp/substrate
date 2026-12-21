# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""What several research scripts share: instances, scores, a cells file, the confirmatory run."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from collections.abc import Callable, Iterable, Mapping
from pathlib import Path
from typing import Any, NamedTuple

from research.swebench.confirmatory import interleave_by_repo
from research.swebench.harness import grade_patch
from research.swebench.solver.firewall import firewall_check
from substrate_assays.assay_format import read_rows

LITE = "princeton-nlp/SWE-bench_Lite"

type Instance = dict[str, Any]
type CellKey = tuple[str, str, int]


class Score(NamedTuple):
    resolved: list[str]
    errors: list[tuple[str, str]]


class Pace(NamedTuple):
    per_minute: float
    minutes_left: float


def across_repos(instances: Iterable[Instance], count: int) -> list[Instance]:
    screened = [instance for instance in instances if firewall_check(instance)[0]]
    return interleave_by_repo(screened)[: max(count, 0)]


def find_instance(instances: Iterable[Instance], instance_id: str) -> Instance:
    return next(instance for instance in instances if instance["instance_id"] == instance_id)


def solve_and_grade_each(
    instances: Iterable[Instance], solve: Callable[[Instance], str], report_root: Path
) -> Score:
    score = Score(resolved=[], errors=[])
    for instance in instances:
        instance_id = instance["instance_id"]
        print(f"\n--- {instance_id} ({instance['repo']}) ---", flush=True)
        try:
            patch = solve(instance)
        except Exception as error:  # noqa: BLE001 — one instance's boundary: a failed solve is data, and the next is tried
            _keep_failure(score, instance_id, "solve", error)
            continue
        if not patch.strip():
            print("  no patch produced", flush=True)
            continue
        print(f"  patch {len(patch)}b; grading (Docker; slow)...", flush=True)
        try:
            is_resolved = grade_patch(
                instance_id, patch, report_root=report_root, dataset_name=LITE
            )
        except Exception as error:  # noqa: BLE001 — one instance's boundary: a failed grade is data, and the next is tried
            _keep_failure(score, instance_id, "grade", error)
            continue
        print(f"  resolved={is_resolved}", flush=True)
        if is_resolved:
            score.resolved.append(instance_id)
    return score


def _keep_failure(score: Score, instance_id: str, step: str, error: Exception) -> None:
    name = type(error).__name__
    print(f"  {step.upper()} FAILED: {name}: {str(error)[:140]}", flush=True)
    score.errors.append((instance_id, f"{step}: {name}"))


def print_score(title: str, settings: str, count: int, score: Score) -> None:
    print(f"\n==================== {title} ====================", flush=True)
    print(f"{settings} | instances={count} | errors={len(score.errors)}", flush=True)
    print(f"RESOLVED: {len(score.resolved)}/{count} -> {score.resolved}", flush=True)
    for instance_id, reason in score.errors:
        print(f"  err {instance_id}: {reason}", flush=True)


def rows_by_cell(cells: Path) -> dict[CellKey, dict[str, Any]]:
    if not cells.exists():
        return {}
    return {
        (str(row["arm"]), str(row["case_id"]), int(row["trial"])): row for row in read_rows(cells)
    }


def one_segment(record: Path) -> list[dict[str, Any]] | None:
    segments = list(record.glob("events*.jsonl"))
    return read_rows(segments[0]) if segments else None


def foreign_fingerprints(rows: Iterable[Mapping[str, Any]], fingerprint: str) -> set[str]:
    return {str(row["config_fp"]) for row in rows if row.get("config_fp")} - {fingerprint}


def append_row(cells: Path, row: Mapping[str, object]) -> None:
    with cells.open("a") as file:
        file.write(json.dumps(row) + "\n")


def pace(done: int, total: int, elapsed_seconds: float) -> Pace:
    per_second = done / max(1e-9, elapsed_seconds)
    return Pace(
        per_minute=per_second * 60, minutes_left=(total - done) / max(1e-9, per_second) / 60
    )


def say(text: str) -> None:
    print(text, flush=True, file=sys.stderr)


def run_confirmatory(settings: Mapping[str, str]) -> None:
    started = time.monotonic()
    try:
        subprocess.run(
            [sys.executable, "-m", "research.scripts.assay_swebench_confirmatory"],
            env={**os.environ, **settings},
            check=True,
        )
    except subprocess.CalledProcessError as error:
        say(f"runner failed (exit {error.returncode}); reading what landed anyway...")
    say(f"runner wall: {time.monotonic() - started:.1f}s")
