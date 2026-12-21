# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Runs the host and container arms over SWE-bench Lite instances and prints the leaderboard.

Usage:
    uv run python research/scripts/assay_matrix_run.py [n] [model] [trials]

The defaults are 5 instances, qwen3-coder:480b-cloud and 1 trial.
Needs the `swebench` extra, git, Docker and an Ollama server.

Environment:
    OLLAMA_BASE_URL  the Ollama server (default http://localhost:11434)
"""

from __future__ import annotations

import argparse
import asyncio
import tempfile
from pathlib import Path

from datasets import load_dataset

from research.assay.report import ArmReport, Report, build_report
from research.assay.run import run_suite
from research.assay.suite import BASELINE, FULL
from research.scripts.utils import LITE, across_repos
from research.swebench.matrix import container_arm, host_arm, swebench_matrix_suite


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("n", nargs="?", type=int, default=5)
    parser.add_argument("model", nargs="?", default="qwen3-coder:480b-cloud")
    parser.add_argument("trials", nargs="?", type=int, default=1)
    arguments = parser.parse_args()

    chosen = across_repos(load_dataset(LITE, split="test"), arguments.n)
    print(
        f"matrix: {len(chosen)} cases x 2 arms x {arguments.trials} trials | "
        f"model={arguments.model}",
        flush=True,
    )
    suite = swebench_matrix_suite(
        chosen,
        [
            host_arm("host", BASELINE, model=arguments.model),
            container_arm("container", FULL, model=arguments.model),
        ],
        report_root="process/runs/assays/matrix",
        dataset_name=LITE,
        control_arm="host",
    )
    records = Path(tempfile.mkdtemp(prefix="matrix-")) / "run"
    print("running the matrix (each cell = a real solve + official grade; slow)...", flush=True)
    results = asyncio.run(run_suite(suite, records, trials=arguments.trials))
    _print_leaderboard(build_report(suite, results))


def _print_leaderboard(report: Report) -> None:
    print("\n==================== SWE-BENCH MATRIX LEADERBOARD ====================", flush=True)
    print(
        f"suite={report.suite} v{report.version} | control={report.control_arm} | "
        f"control_check={report.control_check.state}",
        flush=True,
    )
    print(
        f"{'arm':<12} {'role':<9} {'pass':<7} {'rate':<6} {'Δ-vs-ctrl':<10} {'verdict':<13} "
        f"{'wall_ms':<9}",
        flush=True,
    )
    for arm in report.arms:
        print(_leaderboard_line(arm, is_control=arm.arm == report.control_arm), flush=True)
    print(f"\nnull rule: {report.null_rule}", flush=True)


def _leaderboard_line(arm: ArmReport, *, is_control: bool) -> str:
    delta = "-" if arm.delta_pass_k is None else f"{arm.delta_pass_k:+.2f}"
    verdict = arm.equivalence or ("control" if is_control else "-")
    return (
        f"{arm.arm:<12} {arm.role:<9} {arm.passes}/{arm.n_cases:<5} {arm.pass_rate:<6.2f} "
        f"{delta:<10} {verdict:<13} {arm.elapsed_ms:<9}"
    )


if __name__ == "__main__":
    main()
