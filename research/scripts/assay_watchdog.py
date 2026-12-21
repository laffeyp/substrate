# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Reports a running SWE-bench sweep's health from its cells file and exits nonzero on a halt.

Usage:
    uv run python research/scripts/assay_watchdog.py CELLS [--interval SECONDS] [--tail]

Without --tail it prints one report and exits, with 1 on a halt. With --tail it prints a report
every interval (default 300 seconds) until a halt, and then exits with 2.

It halts when the cells file holds rows and one of these is true:
    the confirmatory runner is not running
    over 85% of at least 40 cells, across at least 3 repositories, carry no patch
    the cells file has not changed for 1800 seconds

It reads no environment variable.
"""

from __future__ import annotations

import argparse
import subprocess
import sys
import time
from collections import Counter
from pathlib import Path

from msgspec import Struct

from substrate_assays.assay_format import read_rows

NO_PATCH_HALT_THRESHOLD = 0.85
MIN_CELLS_FOR_HALT = 40
MIN_REPOS_FOR_HALT = 3
STALL_SECONDS = 1800


class SweepHealth(Struct, frozen=True):
    n_cells: int
    n_passed: int
    n_without_patch: int
    sources: dict[str, int]
    repos: dict[str, int]
    last_write_age_s: int
    n_docker: int
    n_git: int
    is_runner_alive: bool

    @property
    def no_patch_rate(self) -> float:
        return self.n_without_patch / self.n_cells


def main() -> int:
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("cells", type=Path)
    parser.add_argument(
        "--interval", type=int, default=300, help="poll interval seconds (default 300)"
    )
    parser.add_argument("--tail", action="store_true", help="loop forever until Ctrl-C")
    arguments = parser.parse_args()

    if arguments.tail:
        return _watch(arguments.cells, arguments.interval)
    health = _health(arguments.cells)
    print(_line(health), flush=True)
    return 1 if _halt_reason(health) else 0


def _watch(cells: Path, interval: int) -> int:
    while True:
        health = _health(cells)
        clock = time.strftime("%H:%M:%S")
        print(f"[{clock}] {_line(health)}", flush=True)
        reason = _halt_reason(health)
        if reason:
            print(f"[{clock}] WATCHDOG HALT: {reason}", flush=True)
            return 2
        time.sleep(interval)


def _health(cells: Path) -> SweepHealth | None:
    rows = read_rows(cells) if cells.exists() else []
    if not rows:
        return None
    details = [row.get("detail") or "" for row in rows]
    repos = Counter(row["case_id"].split("_1776_")[0] for row in rows)
    return SweepHealth(
        n_cells=len(rows),
        n_passed=sum(1 for row in rows if row["passed"]),
        n_without_patch=sum("no model_patch on the record" in detail for detail in details),
        sources=dict(Counter(row["source"] for row in rows)),
        repos=dict(repos.most_common(5)),
        last_write_age_s=int(time.time() - cells.stat().st_mtime),
        n_docker=_process_count("docker (run|pull)"),
        n_git=_process_count("git clone"),
        is_runner_alive=_is_runner_alive(),
    )


def _is_runner_alive() -> bool:
    return _process_count("python research/scripts/assay_swebench_confirmatory") > 0


def _process_count(pattern: str) -> int:
    found = subprocess.run(["pgrep", "-f", pattern], capture_output=True, text=True)
    return len(found.stdout.split())


def _line(health: SweepHealth | None) -> str:
    if health is None:
        return f"no cells yet; runner_alive={_is_runner_alive()}"
    return (
        f"n={health.n_cells} passed={health.n_passed} "
        f"resolve={health.n_passed / health.n_cells:.2%} "
        f"no_patch={health.n_without_patch}({health.no_patch_rate:.0%}) "
        f"sources={health.sources} repos={health.repos} "
        f"last_write_age={health.last_write_age_s}s "
        f"docker={health.n_docker} git={health.n_git} alive={health.is_runner_alive}"
    )


def _halt_reason(health: SweepHealth | None) -> str | None:
    if health is None:
        return None
    if not health.is_runner_alive:
        return "runner_dead"
    if (
        health.n_cells >= MIN_CELLS_FOR_HALT
        and health.no_patch_rate > NO_PATCH_HALT_THRESHOLD
        and len(health.repos) >= MIN_REPOS_FOR_HALT
    ):
        return (
            f"no_patch_rate={health.no_patch_rate:.0%}>threshold across {len(health.repos)} repos"
        )
    if health.last_write_age_s > STALL_SECONDS:
        return f"stalled_{health.last_write_age_s}s"
    return None


if __name__ == "__main__":
    sys.exit(main())
