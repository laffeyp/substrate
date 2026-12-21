# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Runs the solver arm on a few SWE-bench Lite instances and counts verdicts and rate limits.

Usage, from the repository root:
    uv run python research/scripts/smoke_shim_under_load.py

Needs the `swebench` extra, git, Docker and an Ollama server.

Environment, all optional:
    SUBSTRATE_SMOKE_N      instances (default 5)
    SUBSTRATE_SMOKE_MODEL  the model (default deepseek-v4-pro:cloud)
    SUBSTRATE_OLLAMA_TIER  rate limits to keep to: local, free, pro or max (default pro)
    SUBSTRATE_SMOKE_OUT    output folder (default process/smokes/<time>_smoke)
    OLLAMA_BASE_URL        the Ollama server (default http://localhost:11434)

The other SWEBENCH_ variables of assay_swebench_confirmatory.py pass through to it, save those
this script sets: LIMIT, TRIALS, MODELS, N, ARMS, CELLS, SCRATCH, OLLAMA_TIER,
SKIP_MODEL_PREFLIGHT, DATASET and SPLIT.
"""

from __future__ import annotations

import os
import time
from collections import Counter
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

from research.scripts.utils import LITE, one_segment, run_confirmatory, say
from substrate.event.kinds import RUN_FINALISED, RUN_STARTED
from substrate_assays.assay_format import REASON_RATE_LIMITED, Verdict, read_rows

MOST_RATE_LIMITED_PERCENT = 20.0


def main() -> None:
    count = int(os.environ.get("SUBSTRATE_SMOKE_N", "5"))
    model = os.environ.get("SUBSTRATE_SMOKE_MODEL", "deepseek-v4-pro:cloud")
    tier = os.environ.get("SUBSTRATE_OLLAMA_TIER", "pro")
    out = Path(os.environ.get("SUBSTRATE_SMOKE_OUT", f"process/smokes/{int(time.time())}_smoke"))
    out.mkdir(parents=True, exist_ok=True)
    say(f"smoke: N={count} instances, model={model}, tier={tier}, out={out}")
    say("invokes the confirmatory runner with SWEBENCH_LIMIT=N against the light topology.")
    say("---")
    cells, records = out / "cells.jsonl", out / "records"
    say(f"invoking runner (SWEBENCH_LIMIT={count})...")
    run_confirmatory(
        {
            "SWEBENCH_LIMIT": str(count),
            "SWEBENCH_TRIALS": "1",
            "SWEBENCH_MODELS": model,
            "SWEBENCH_N": "1",
            "SWEBENCH_ARMS": "solver",
            "SWEBENCH_CELLS": str(cells),
            "SWEBENCH_SCRATCH": str(records),
            "SWEBENCH_OLLAMA_TIER": tier,
            "SWEBENCH_SKIP_MODEL_PREFLIGHT": "0",
            "SWEBENCH_DATASET": LITE,
            "SWEBENCH_SPLIT": "test",
        }
    )
    if not cells.exists():
        say(f"no cells.jsonl at {cells} — runner may not have written any rows")
        raise SystemExit(1)
    _report(read_rows(cells))
    say(f"\ncells: {cells}")
    say(f"records: {records}")


def _report(rows: Sequence[Mapping[str, Any]]) -> None:
    verdicts = Counter(str(row.get("verdict", "")) for row in rows)
    reasons = Counter(reason for row in rows if (reason := str(row.get("reason", ""))))
    say(f"\ncells recorded: {len(rows)}")
    say("verdict distribution:")
    for verdict, count in sorted(verdicts.items()):
        say(f"  {verdict}: {count}")
    if reasons:
        say("reason distribution:")
        for reason, count in reasons.most_common():
            say(f"  {reason}: {count}")
    say("\nper-cell record shape:")
    for row in rows:
        say(cell_line(row))
    _report_rate_limits(
        reasons[REASON_RATE_LIMITED], n_ungraded=verdicts[Verdict.NO_VERDICT], n_cells=len(rows)
    )


def cell_line(row: Mapping[str, Any]) -> str:
    case_id, root = row.get("case_id", "?"), Path(str(row.get("root", "")))
    if not root.exists():
        return f"  {case_id}: root absent"
    events = one_segment(root)
    if events is None:
        return f"  {case_id}: no segments in {root}"
    kinds = Counter(event.get("kind") for event in events)
    return (
        f"  {case_id} verdict={row.get('verdict', '?'):>10s} "
        f"selected={kinds['SelectedPatch']} usage={kinds['ModelUsage']} "
        f"wall={_wall_ms(events)}ms"
    )


def _wall_ms(events: Sequence[Mapping[str, Any]]) -> int:
    started = _time_of(RUN_STARTED, events)
    finalised = _time_of(RUN_FINALISED, events)
    if started is None or finalised is None:
        return 0
    return int((finalised - started) * 1000)


def _time_of(kind: str, events: Sequence[Mapping[str, Any]]) -> float | None:
    return next((float(event["t"]) for event in events if event.get("kind") == kind), None)


def _report_rate_limits(n_limited: int, *, n_ungraded: int, n_cells: int) -> None:
    say("\nrate-limit signal:")
    say(f"  rate_limited cells: {n_limited} / {n_cells}")
    say(f"  no_verdict cells:   {n_ungraded} / {n_cells}")
    if not n_limited:
        return
    percent = 100.0 * n_limited / n_cells
    if percent > MOST_RATE_LIMITED_PERCENT:
        say(
            f"  WARN: rate_limited fraction {percent:.1f}% > 20% — `RateLimitedResponder`'s "
            "Sprint 168 fix is insufficient at this concurrency + tier + model. Do NOT fire "
            "Verified against `RateLimitedResponder`; wait for roadmap v2 S5.2's "
            "`RateLimitProducer`."
        )
    else:
        say(
            f"  OK: rate_limited fraction {percent:.1f}% ≤ 20% — `RateLimitedResponder`'s "
            "Sprint 168 fix holds at this N. Sprint 168's semaphore-release does what the "
            "mock proved."
        )


if __name__ == "__main__":
    main()
