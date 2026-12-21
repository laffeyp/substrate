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

import os
import time
from collections import Counter
from collections.abc import Sequence
from pathlib import Path
from typing import Any

from research.scripts.utils import LITE, one_segment, run_confirmatory, say
from substrate_assays.assay_format import Verdict, read_rows

ARM = "tool_loop_container"


def main() -> None:
    count = int(os.environ.get("SUBSTRATE_ARM_N", "5"))
    model = os.environ.get("SUBSTRATE_ARM_MODEL", "deepseek-v4-pro:cloud")
    tier = os.environ.get("SUBSTRATE_OLLAMA_TIER", "pro")
    out = Path(
        os.environ.get(
            "SUBSTRATE_ARM_OUT", f"process/smokes/{int(time.time())}_container_arm_n{count}"
        )
    )
    out.mkdir(parents=True, exist_ok=True)
    say(f"container_arm smoke: N={count} instances, model={model}, tier={tier}, out={out}")
    say("---")
    cells = out / "cells.jsonl"
    run_confirmatory(
        {
            "SWEBENCH_LIMIT": str(count),
            "SWEBENCH_TRIALS": "1",
            "SWEBENCH_MODELS": model,
            "SWEBENCH_ARMS": "matrix",
            "SWEBENCH_CELLS": str(cells),
            "SWEBENCH_SCRATCH": str(out / "records"),
            "SWEBENCH_OLLAMA_TIER": tier,
            "SWEBENCH_DATASET": LITE,
            "SWEBENCH_SPLIT": "test",
        }
    )
    if not cells.exists():
        say(f"no cells.jsonl at {cells}")
        raise SystemExit(1)
    rows = read_rows(cells)
    say(f"\ncells recorded: {len(rows)}")
    _report([row for row in rows if row.get("arm") == ARM])


def _report(rows: Sequence[dict[str, Any]]) -> None:
    verdicts = Counter(str(row.get("verdict", "")) for row in rows)
    n_selected = sum(_has_selected_patch(Path(str(row.get("root", "")))) for row in rows)
    say(f"container_arm rows: {len(rows)}")
    say("container_arm verdicts:")
    for verdict, count in sorted(verdicts.items()):
        say(f"  {verdict}: {count}")
    say(f"\ncontainer_arm cells emitting SelectedPatch: {n_selected} / {len(rows)}")

    passes, n_ungraded = verdicts[Verdict.PASS], verdicts[Verdict.NO_VERDICT]
    graded = passes + verdicts[Verdict.FAIL]
    say("\ncontainer_arm signal on this N:")
    say(f"  attempted={len(rows)}  graded={graded}  passes={passes}  no_verdict={n_ungraded}")
    say(
        f"  resolve_rate on graded: {passes / graded if graded else 0.0:.3f} "
        f"(±~0.4 at n={graded} — smoke-scale, not confirmatory)"
    )
    if n_selected == len(rows) and n_ungraded == 0:
        say(
            "\nOK: container_arm emitted SelectedPatch on every cell with zero NO_VERDICT — "
            "the paper's natural-experiment counter-argument now has its first behavioral "
            "evidence at n=5. Scale up before citing as confirmed."
        )
    else:
        say(
            "\nWARN: container_arm did not emit SelectedPatch on every cell, or produced "
            "NO_VERDICT rows. The paper's natural-experiment claim needs the caveat or "
            "the arm needs a fix before the claim carries weight."
        )


def _has_selected_patch(root: Path) -> bool:
    return any(event.get("kind") == "SelectedPatch" for event in one_segment(root) or ())


if __name__ == "__main__":
    main()
