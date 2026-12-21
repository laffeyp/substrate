# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Runs the solver arm on SWE-bench Lite instances across repos and prints which resolve.

Usage:
    uv run python research/scripts/assay_swebench_run.py [n_instances] [model]

The defaults are 8 instances and qwen3-coder:480b-cloud.
Needs the `swebench` extra, git, Docker and an Ollama server.

Environment:
    OLLAMA_BASE_URL  the Ollama server (default http://localhost:11434)
"""

from __future__ import annotations

import argparse
import asyncio
import tempfile
from pathlib import Path
from typing import NamedTuple, cast

from datasets import load_dataset

from research.assay.oracle import Oracle
from research.assay.run import run_arm_on_case
from research.assay.suite import FULL, Arm, Case, Topology
from research.scripts.utils import LITE, Instance, across_repos
from research.swebench.arms import solver_topology_from_payload
from research.swebench.oracles import swebench_record_oracle
from research.swebench.suite import PreparedPayload, prepare_swebench_case
from substrate_language_models.ollama.responder import OllamaResponder

N_DRAFTS = 2


class Attempts(NamedTuple):
    attempted: list[str]
    resolved: list[str]
    skipped: list[tuple[str, str]]


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("n_instances", nargs="?", type=int, default=8)
    parser.add_argument("model", nargs="?", default="qwen3-coder:480b-cloud")
    arguments = parser.parse_args()

    chosen = across_repos(load_dataset(LITE, split="test"), arguments.n_instances)
    print(
        f"chosen {len(chosen)} instances across repos: "
        f"{sorted({instance['repo'] for instance in chosen})}",
        flush=True,
    )
    arm = _solver_arm(arguments.model)
    oracle = swebench_record_oracle(report_root=Path("process/runs/assays/run"), dataset_name=LITE)
    records = Path(tempfile.mkdtemp(prefix="assay-run-"))
    attempts = Attempts(attempted=[], resolved=[], skipped=[])
    for instance in chosen:
        _attempt(instance, arm, oracle, records, attempts)
    _print_attempts(arguments.model, len(chosen), attempts)


def _solver_arm(model: str) -> Arm:
    def build(case: Case) -> Topology:
        responders = [OllamaResponder(model, max_tokens=2048) for _ in range(N_DRAFTS)]
        payload = cast(PreparedPayload, case.payload)
        return solver_topology_from_payload(payload, responders, n=N_DRAFTS, max_rounds=2)

    return Arm(name="solver", role=FULL, build=build)


def _attempt(
    instance: Instance, arm: Arm, oracle: Oracle, records: Path, attempts: Attempts
) -> None:
    instance_id = instance["instance_id"]
    print(f"\n--- {instance_id} ({instance['repo']}) ---", flush=True)
    try:
        case = prepare_swebench_case(instance)
    except Exception as error:  # noqa: BLE001 — one instance's boundary: a repository that cannot be set up is data
        name, message = type(error).__name__, str(error)
        print(f"  SKIPPED (setup failed): {name}: {message[:160]}", flush=True)
        attempts.skipped.append((instance_id, f"{name}: {message[:120]}"))
        return
    try:
        run = asyncio.run(run_arm_on_case(arm, case, oracle, records / case.case_id))
    except Exception as error:  # noqa: BLE001 — one instance's boundary: a run that fails is data
        name, message = type(error).__name__, str(error)
        print(f"  RUN FAILED: {name}: {message[:160]}", flush=True)
        attempts.skipped.append((instance_id, f"run: {name}: {message[:110]}"))
        return
    attempts.attempted.append(instance_id)
    if run.result.passed:
        attempts.resolved.append(instance_id)
    print(
        f"  resolved={run.result.passed} | {run.result.detail} | "
        f"calls={run.usage.model_calls} elapsed_ms={run.elapsed_ms}",
        flush=True,
    )


def _print_attempts(model: str, n_chosen: int, attempts: Attempts) -> None:
    n_attempted, n_resolved = len(attempts.attempted), len(attempts.resolved)
    print("\n==================== REAL RUN RESULT ====================", flush=True)
    print(f"model: {model}  (n_drafts={N_DRAFTS})", flush=True)
    print(
        f"chosen: {n_chosen} | attempted: {n_attempted} | "
        f"could-not-attempt: {len(attempts.skipped)}",
        flush=True,
    )
    print(
        f"RESOLVED: {n_resolved}/{n_attempted} attempted "
        f"({n_resolved}/{n_chosen} of chosen) -> {attempts.resolved}",
        flush=True,
    )
    if attempts.skipped:
        print("\ncould-not-attempt (the multi-repo work that's NOT done):", flush=True)
        for instance_id, reason in attempts.skipped:
            print(f"  {instance_id}: {reason}", flush=True)


if __name__ == "__main__":
    main()
