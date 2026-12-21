# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Prints counts and spreads of verdicts, sources, repos, wall time and tokens from a cells file.

Usage:
    uv run python research/scripts/summarize_wire_check.py CELLS

It reads no environment variable. It exits 64 when the file is not given or not found, and 65
when it holds no rows.
"""

from __future__ import annotations

import sys
from collections import Counter, defaultdict
from collections.abc import Sequence
from pathlib import Path
from statistics import median
from typing import Any

from substrate_assays.assay_format import read_rows

type Rows = Sequence[dict[str, Any]]


def main() -> int:
    if len(sys.argv) != 2:
        print("usage: summarize_wire_check.py <cells.jsonl>", file=sys.stderr)
        return 64
    path = Path(sys.argv[1])
    if not path.exists():
        print(f"no such file: {path}", file=sys.stderr)
        return 64
    rows = read_rows(path)
    if not rows:
        print("cells.jsonl is empty", file=sys.stderr)
        return 65

    print(f"# {path}\n")
    print(f"cells: {len(rows)}\n")
    _print_shares("verdicts", rows, "verdict")
    _print_shares("sources", rows, "source")
    _print_reasons(rows)
    _print_repos(rows)
    _print_elapsed(rows)
    measured = [row for row in rows if row.get("source") == "run"]
    if measured:
        _print_calls(measured)
        _print_tokens(measured)
    return 0


def _print_shares(title: str, rows: Rows, key: str) -> None:
    print(f"## {title}")
    counts = Counter(str(row.get(key, "")) for row in rows)
    for value, count in sorted(counts.items()):
        print(f"  {value:12s}  {count:5d}  ({100 * count / len(rows):5.1f}%)")
    print()


def _print_reasons(rows: Rows) -> None:
    counts = Counter(str(r.get("reason", "")) for r in rows if r.get("verdict") == "no_verdict")
    if not counts:
        return
    print("## no_verdict reasons")
    for reason, count in sorted(counts.items()):
        print(f"  {reason:24s}  {count:5d}")
    print()


def _print_repos(rows: Rows) -> None:
    by_repo: defaultdict[str, list[float]] = defaultdict(list)
    for row in rows:
        repo, marker, _ = str(row.get("case_id", "")).partition("_1776_")
        by_repo[repo if marker else "unknown"].append(_seconds(row))
    print("## per-repo cells")
    for repo, seconds in sorted(by_repo.items()):
        print(
            f"  {repo:24s}  cells={len(seconds):4d}  median_wall={median(seconds):6.1f}s  "
            f"max_wall={max(seconds):7.1f}s"
        )
    print()


def _print_elapsed(rows: Rows) -> None:
    seconds = [_seconds(row) for row in rows]
    print("## elapsed (per-cell wall, seconds)")
    print(
        f"  min={min(seconds):6.1f}  median={median(seconds):6.1f}  "
        f"p95={_p95(seconds):7.1f}  max={max(seconds):7.1f}"
    )
    print()


def _print_calls(measured: Rows) -> None:
    calls = [_count(row, "model_calls") for row in measured]
    print("## model_calls (RUN cells only)")
    print(
        f"  min={min(calls)}  median={median(calls):.0f}  p95={_p95(calls):.0f}  max={max(calls)}"
    )
    print()


def _print_tokens(measured: Rows) -> None:
    prompt = [_count(row, "prompt_tokens") for row in measured]
    completion = [_count(row, "completion_tokens") for row in measured]
    print("## tokens (RUN cells only)")
    print(f"  prompt   total={sum(prompt):,}   median={median(prompt):.0f}")
    print(f"  compl.   total={sum(completion):,}   median={median(completion):.0f}")


def _seconds(row: dict[str, Any]) -> float:
    return float(row.get("elapsed_ms") or 0) / 1000


def _count(row: dict[str, Any], key: str) -> int:
    return int(row.get(key) or 0)


def _p95(values: Sequence[float]) -> float:
    return sorted(values)[int(0.95 * (len(values) - 1))]


if __name__ == "__main__":
    sys.exit(main())
