# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Runs the SWE-bench matrix on a few Lite instances and prints the container arm's results.

Usage, from the repository root:
    uv run python research/scripts/smoke_container_arm_n5.py

Needs the `swebench` extra, git, Docker and an Ollama server.

Environment, required by the matrix:
    SWEBENCH_ENSEMBLE      comma-separated models of the ensemble arm
    SWEBENCH_K             drafts of the matched-compute arm, 1 or more

Environment, optional:
    SUBSTRATE_ARM_N        instances (default 5)
    SUBSTRATE_ARM_MODEL    the model (default deepseek-v4-pro:cloud)
    SUBSTRATE_OLLAMA_TIER  rate limits to keep to: local, free, pro or max (default pro)
    SUBSTRATE_ARM_OUT      output folder (default process/smokes/<time>_container_arm_n<N>)
    OLLAMA_BASE_URL        the Ollama server (default http://localhost:11434)

The other SWEBENCH_ variables of assay_swebench_confirmatory.py pass through to it, save those
this script sets: LIMIT, TRIALS, MODELS, ARMS, CELLS, SCRATCH, OLLAMA_TIER, DATASET and SPLIT.
"""

from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path


def _env(name: str, default: str | None = None) -> str:
    v = os.environ.get(name, default)
    if v is None:
        raise SystemExit(f"required env var missing: {name}")
    return v


N = int(_env("SUBSTRATE_ARM_N", "5"))
MODEL = _env("SUBSTRATE_ARM_MODEL", "deepseek-v4-pro:cloud")
TIER = _env("SUBSTRATE_OLLAMA_TIER", "pro")
OUT_DIR = Path(_env("SUBSTRATE_ARM_OUT", f"process/smokes/{int(time.time())}_container_arm_n{N}"))


def _main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    print(
        f"container_arm smoke: N={N} instances, model={MODEL}, tier={TIER}, out={OUT_DIR}",
        flush=True,
        file=sys.stderr,
    )
    print("---", flush=True, file=sys.stderr)

    import subprocess

    cells_path = OUT_DIR / "cells.jsonl"
    env = os.environ.copy()
    env.update(
        {
            "SWEBENCH_LIMIT": str(N),
            "SWEBENCH_TRIALS": "1",
            "SWEBENCH_MODELS": MODEL,
            "SWEBENCH_ARMS": "matrix",
            "SWEBENCH_CELLS": str(cells_path),
            "SWEBENCH_SCRATCH": str(OUT_DIR / "records"),
            "SWEBENCH_OLLAMA_TIER": TIER,
            "SWEBENCH_DATASET": "princeton-nlp/SWE-bench_Lite",
            "SWEBENCH_SPLIT": "test",
        }
    )
    started = time.monotonic()
    try:
        subprocess.run(
            [sys.executable, "-m", "research.scripts.assay_swebench_confirmatory"],
            env=env,
            check=True,
        )
    except subprocess.CalledProcessError as exc:
        print(
            f"runner failed (exit {exc.returncode}); reading what landed anyway...",
            flush=True,
            file=sys.stderr,
        )
    print(
        f"runner wall: {time.monotonic() - started:.1f}s",
        flush=True,
        file=sys.stderr,
    )

    if not cells_path.exists():
        print(f"no cells.jsonl at {cells_path}", flush=True, file=sys.stderr)
        raise SystemExit(1)

    rows = [json.loads(line) for line in cells_path.read_text().splitlines() if line.strip()]
    print(f"\ncells recorded: {len(rows)}", flush=True, file=sys.stderr)

    ca_rows = [r for r in rows if str(r.get("arm", "")) == "tool_loop_container"]
    print(f"container_arm rows: {len(ca_rows)}", flush=True, file=sys.stderr)

    verdict_ct: dict[str, int] = {}
    for r in ca_rows:
        v = str(r.get("verdict", ""))
        verdict_ct[v] = verdict_ct.get(v, 0) + 1
    print("container_arm verdicts:", flush=True, file=sys.stderr)
    for v, c in sorted(verdict_ct.items()):
        print(f"  {v}: {c}", flush=True, file=sys.stderr)

    have_selected = 0
    for r in ca_rows:
        root = Path(str(r.get("root", "")))
        if not root.exists():
            continue
        segs = list(root.glob("events*.jsonl"))
        if not segs:
            continue
        events = [json.loads(line) for line in segs[0].read_text().splitlines() if line.strip()]
        if any(e.get("kind") == "SelectedPatch" for e in events):
            have_selected += 1
    print(
        f"\ncontainer_arm cells emitting SelectedPatch: {have_selected} / {len(ca_rows)}",
        flush=True,
        file=sys.stderr,
    )

    passes = verdict_ct.get("pass", 0)
    fails = verdict_ct.get("fail", 0)
    no_verdict = verdict_ct.get("no_verdict", 0)
    graded = passes + fails
    resolve_rate = passes / graded if graded else 0.0
    print("\ncontainer_arm signal on this N:", flush=True, file=sys.stderr)
    print(
        f"  attempted={len(ca_rows)}  graded={graded}  passes={passes}  no_verdict={no_verdict}",
        flush=True,
        file=sys.stderr,
    )
    print(
        f"  resolve_rate on graded: {resolve_rate:.3f} "
        f"(±~0.4 at n={graded} — smoke-scale, not confirmatory)",
        flush=True,
        file=sys.stderr,
    )

    if have_selected == len(ca_rows) and no_verdict == 0:
        print(
            "\nOK: container_arm emitted SelectedPatch on every cell with zero NO_VERDICT — "
            "the paper's natural-experiment counter-argument now has its first behavioral "
            "evidence at n=5. Scale up before citing as confirmed.",
            flush=True,
            file=sys.stderr,
        )
    else:
        print(
            "\nWARN: container_arm did not emit SelectedPatch on every cell, or produced "
            "NO_VERDICT rows. The paper's natural-experiment claim needs the caveat or "
            "the arm needs a fix before the claim carries weight.",
            flush=True,
            file=sys.stderr,
        )


if __name__ == "__main__":
    _main()
