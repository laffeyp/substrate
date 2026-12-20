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

import sys
from collections import defaultdict
from pathlib import Path

from datasets import load_dataset

sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent))

from research.swebench.harness import grade_patch  # noqa: E402
from research.swebench.container_agent import solve_in_container  # noqa: E402
from substrate_language_models.ollama.responder import OllamaResponder  # noqa: E402
from research.swebench.solver.firewall import firewall_check  # noqa: E402

N = int(sys.argv[1]) if len(sys.argv) > 1 else 5
MODEL = sys.argv[2] if len(sys.argv) > 2 else "qwen3-coder:480b-cloud"
MAX_STEPS = int(sys.argv[3]) if len(sys.argv) > 3 else 8


def _pick_spanning_repos(dataset, n):
    by_repo = defaultdict(list)
    for inst in dataset:
        ok, _ = firewall_check(inst)
        if ok:
            by_repo[inst["repo"]].append(inst)
    picked, repos, i = [], sorted(by_repo), 0
    while len(picked) < n and any(by_repo[r] for r in repos):
        r = repos[i % len(repos)]
        if by_repo[r]:
            picked.append(by_repo[r].pop(0))
        i += 1
    return picked


def main() -> None:
    ds = list(load_dataset("princeton-nlp/SWE-bench_Lite", split="test"))
    chosen = _pick_spanning_repos(ds, N)
    print(
        f"{len(chosen)} instances across {sorted({c['repo'] for c in chosen})} | "
        f"model={MODEL} max_steps={MAX_STEPS}",
        flush=True,
    )
    responder = OllamaResponder(MODEL, max_tokens=2048)

    resolved, errors = [], []
    for inst in chosen:
        iid = inst["instance_id"]
        print(f"\n--- {iid} ({inst['repo']}) ---", flush=True)
        try:
            patch = solve_in_container(inst, responder, max_steps=MAX_STEPS)
        except Exception as exc:  # noqa: BLE001
            print(f"  SOLVE FAILED: {type(exc).__name__}: {str(exc)[:140]}", flush=True)
            errors.append((iid, f"solve: {type(exc).__name__}"))
            continue
        if not patch.strip():
            print("  no patch produced", flush=True)
            continue
        print(f"  patch {len(patch)}b; grading (Docker; slow)...", flush=True)
        try:
            ok = grade_patch(
                iid,
                patch,
                report_root=Path("process/runs/assays/container"),
                dataset_name="princeton-nlp/SWE-bench_Lite",
            )
        except Exception as exc:  # noqa: BLE001
            print(f"  GRADE FAILED: {type(exc).__name__}: {str(exc)[:140]}", flush=True)
            errors.append((iid, f"grade: {type(exc).__name__}"))
            continue
        print(f"  resolved={ok}", flush=True)
        if ok:
            resolved.append(iid)

    print("\n==================== CONTAINER-BACKEND SCORE ====================", flush=True)
    print(
        f"model={MODEL} max_steps={MAX_STEPS} | instances={len(chosen)} | errors={len(errors)}",
        flush=True,
    )
    print(f"RESOLVED: {len(resolved)}/{len(chosen)} -> {resolved}", flush=True)
    for iid, why in errors:
        print(f"  err {iid}: {why}", flush=True)


if __name__ == "__main__":
    main()
