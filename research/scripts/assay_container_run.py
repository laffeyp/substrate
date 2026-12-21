# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Solves SWE-bench Lite instances with the container agent and prints how many resolve.

Usage:
    uv run python research/scripts/assay_container_run.py [n] [model] [max_steps]

The defaults are 5 instances, qwen3-coder:480b-cloud and 8 steps.
Needs the `swebench` extra, Docker and an Ollama server.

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
from research.swebench.container_agent import solve_in_container
from substrate_language_models.ollama.responder import OllamaResponder


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("n", nargs="?", type=int, default=5)
    parser.add_argument("model", nargs="?", default="qwen3-coder:480b-cloud")
    parser.add_argument("max_steps", nargs="?", type=int, default=8)
    arguments = parser.parse_args()

    chosen = across_repos(load_dataset(LITE, split="test"), arguments.n)
    settings = f"model={arguments.model} max_steps={arguments.max_steps}"
    repos = sorted({instance["repo"] for instance in chosen})
    print(f"{len(chosen)} instances across {repos} | {settings}", flush=True)
    responder = OllamaResponder(arguments.model, max_tokens=2048)

    def solve(instance: Instance) -> str:
        return solve_in_container(instance, responder, max_steps=arguments.max_steps)

    score = solve_and_grade_each(chosen, solve, Path("process/runs/assays/container"))
    print_score("CONTAINER-BACKEND SCORE", settings, len(chosen), score)


if __name__ == "__main__":
    main()
