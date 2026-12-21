# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Solves one SWE-bench instance with a real Ollama model and grades the chosen patch in Docker.

Usage:
    uv run python research/scripts/solve_instance.py [instance_id] [model]

The defaults are pallets__flask-4045 and qwen2.5-coder:7b.
Needs the `swebench` extra, git, Docker and an Ollama server.

Environment:
    OLLAMA_BASE_URL  the Ollama server (default http://localhost:11434)
"""

from __future__ import annotations

import argparse
import asyncio
import hashlib
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

from datasets import load_dataset

from research.scripts.utils import LITE, Instance, find_instance
from research.swebench.harness import run_swebench
from research.swebench.predictions import make_prediction, read_resolved
from research.swebench.solver.assemble import swebench_repair_topology
from research.swebench.solver.firewall import firewall_check
from research.swebench.solver.localize import full_recall_at_k, recall_at_k
from research.swebench.workspace import host_clone
from substrate import read_record
from substrate_language_models.ollama.responder import OllamaResponder

N = 2
MAX_ROUNDS = 2
MODEL_NAME = "substrate-solver"


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("instance_id", nargs="?", default="pallets__flask-4045")
    parser.add_argument("model", nargs="?", default="qwen2.5-coder:7b")
    arguments = parser.parse_args()

    instance = find_instance(load_dataset(LITE, split="test"), arguments.instance_id)
    is_screened, reason = firewall_check(instance)
    print(f"firewall_check: {is_screened} — {reason}", flush=True)
    if not is_screened:
        sys.exit(2)

    gold_files = _added_files(instance["patch"])
    events = _solve(instance, arguments.model, gold_files)
    selected = _print_findings(events, gold_files)
    if selected is None:
        print(
            "\n=== no SelectedPatch — nothing to grade "
            "(exploratory run, expected for a weak model) ===",
            flush=True,
        )
        return
    _grade(arguments.instance_id, arguments.model, selected["model_patch"])


def _added_files(diff: str) -> set[str]:
    return {
        line[6:]
        for line in diff.splitlines()
        if line.startswith("+++ b/") and line[6:] != "dev/null"
    }


def _solve(instance: Instance, model: str, gold_files: set[str]) -> list[dict[str, Any]]:
    url, base_commit = f"https://github.com/{instance['repo']}", instance["base_commit"]
    print(f"cloning {url} @ {base_commit[:10]} ...", flush=True)
    base = host_clone(url, base_commit)
    files = subprocess.run(
        ["git", "-C", base, "ls-files"], capture_output=True, text=True
    ).stdout.split()
    print(f"repo: {len(files)} files; gold touches {sorted(gold_files)}", flush=True)
    topology = swebench_repair_topology(
        responders=[OllamaResponder(model, max_tokens=2048, num_ctx=32768) for _ in range(N)],
        base_checkout=base,
        issue=instance["problem_statement"],
        repo_skeleton="\n".join(files),
        known_files=set(files),
        n=N,
        max_rounds=MAX_ROUNDS,
    )
    record = Path(tempfile.mkdtemp(prefix="solve-run-")) / "run"
    print(
        f"\nrunning the solver with {model} (n={N}, real model + real container; slow)...",
        flush=True,
    )
    asyncio.run(topology.run(record))
    return list(read_record(record))


def _print_findings(events: list[dict[str, Any]], gold_files: set[str]) -> dict[str, Any] | None:
    suspect = next((e["payload"]["files"] for e in events if e["kind"] == "SuspectFiles"), [])
    applied = [event for event in events if event["kind"] == "AppliedPatch"]
    selected = next((e["payload"] for e in events if e["kind"] == "SelectedPatch"), None)
    print(f"\nLOCALIZE suspect files: {suspect}", flush=True)
    print(
        f"  recall@k: {recall_at_k(suspect, gold_files):.2f}  "
        f"full_recall@k: {full_recall_at_k(suspect, gold_files)}",
        flush=True,
    )
    print(f"REPAIR applied patches: {len(applied)}/{N}", flush=True)
    chosen = "NOTHING (no candidate survived)" if selected is None else f"slot {selected['slot']}"
    print(f"SELECT chose: {chosen}", flush=True)
    return selected


def _grade(instance_id: str, model: str, model_patch: str) -> None:
    print("\ngrading the chosen patch with the swebench oracle (Docker)...", flush=True)
    patch_hash = hashlib.sha1(model_patch.encode(), usedforsecurity=False).hexdigest()[:8]
    run_id = f"solve-{model.split(':')[0].replace('/', '_')}-{patch_hash}"
    reports = Path("process/runs/smokes/solves") / instance_id
    run_swebench(
        [make_prediction(instance_id, model_patch, model_name=MODEL_NAME)],
        dataset_name=LITE,
        run_id=run_id,
        instance_ids=[instance_id],
        report_dir=reports,
        max_workers=1,
    )
    is_resolved = read_resolved(reports, run_id, MODEL_NAME, instance_id)
    print(
        f"\n=== RESOLVED: {is_resolved} ===  "
        f"(real model {model}, exploratory, n={N}, run_id={run_id})",
        flush=True,
    )


if __name__ == "__main__":
    main()
