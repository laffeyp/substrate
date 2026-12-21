# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Solves SWE-bench Lite instances with the host backend and prints how many resolve.

Usage:
    uv run python research/scripts/assay_host_run.py [n_instances] [model]

The defaults are 5 instances and qwen3-coder:480b-cloud.
Needs the `swebench` extra, git, Docker and an Ollama server.

Environment:
    OLLAMA_BASE_URL  the Ollama server (default http://localhost:11434)
"""

from __future__ import annotations

import argparse
from pathlib import Path

from datasets import load_dataset

from research.scripts.utils import (
    LITE,
    Instance,
    across_repos,
    print_score,
    solve_and_grade_each,
)
from research.swebench.host import solve_on_host
from substrate_language_models.ollama.responder import OllamaResponder


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("n_instances", nargs="?", type=int, default=5)
    parser.add_argument("model", nargs="?", default="qwen3-coder:480b-cloud")
    arguments = parser.parse_args()

    chosen = across_repos(load_dataset(LITE, split="test"), arguments.n_instances)
    settings = f"model={arguments.model}"
    repos = sorted({instance["repo"] for instance in chosen})
    print(f"{len(chosen)} instances across {repos} | {settings}", flush=True)
    responder = OllamaResponder(arguments.model, max_tokens=2048)

    def solve(instance: Instance) -> str:
        return solve_on_host(instance, responder)

    score = solve_and_grade_each(chosen, solve, Path("process/runs/assays/host"))
    print_score("HOST-BACKEND SCORE", settings, len(chosen), score)


if __name__ == "__main__":
    main()
