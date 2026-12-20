---
id: 247
status: pending
phase: 5
pass_kind: functional
---

# Sprint 247 — the watchdog and the summary read a sweep by its parts

## scope

`assay_watchdog.py` passes a dict of twelve keys between three functions; it becomes the Struct `SweepHealth`. `summarize_wire_check.py` prints seven sections in one `main`; each becomes a function. Both read the cells with `read_rows`.

## prerequisites

- 013 (`substrate_assays`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `research/scripts/assay_watchdog.py`
- `research/scripts/summarize_wire_check.py`
- `src/substrate_assays/assay_format.py`, `read_rows`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The watchdog keeps `cells`, `--interval` and `--tail`, its three reasons to halt, and its exit codes 0, 1 and 2. A file without rows never halts it.
- The summary keeps its argument and its exit codes 64, 65 and 0.
- Both print the same lines, letter for letter.

## artifact contract

### Files created

- none

### Files modified

- `research/scripts/assay_watchdog.py`
- `research/scripts/summarize_wire_check.py`

### Edits

1. **`research/scripts/assay_watchdog.py`**. The docstring stays. Everything after it. New:

```python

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
        return f"no_patch_rate={health.no_patch_rate:.0%}>threshold across {len(health.repos)} repos"
    if health.last_write_age_s > STALL_SECONDS:
        return f"stalled_{health.last_write_age_s}s"
    return None


if __name__ == "__main__":
    sys.exit(main())
```

2. **`research/scripts/summarize_wire_check.py`**. The docstring stays. Everything after it. New:

```python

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
```

3. The format:

```
uv run --locked --extra dev --python 3.12 ruff format research/scripts/assay_watchdog.py research/scripts/summarize_wire_check.py
```

### Content assertions

- The summary of a kept run is the one the old script printed, byte for byte:

```
sh -c 'test "$(uv run --locked --extra dev --python 3.12 python research/scripts/summarize_wire_check.py process/runs/assays/wire_check_n10_2026-08-10/cells.jsonl | shasum -a 256 | cut -d" " -f1)" = 913d74f59769801b8bf5abc28be27cb5c15c16edc7baf67b7c198ca888393872'
```

- The summary's refusals keep their codes:

```
sh -c 'run="uv run --locked --extra dev --python 3.12 python research/scripts/summarize_wire_check.py"; $run; test $? -eq 64 || exit 1; $run no-such.jsonl; test $? -eq 64 || exit 1; $run /dev/null; test $? -eq 65'
```

- The watchdog halts on a kept run, whose runner is gone, and not on a file that is not there:

```
sh -c 'run="uv run --locked --extra dev --python 3.12 python research/scripts/assay_watchdog.py"; told=$($run process/runs/assays/wire_check_n10_2026-08-10/cells.jsonl); test $? -eq 1 || exit 1; echo "$told" | grep -qF "n=10 passed=3 resolve=30.00% no_patch=3(30%) sources={'"'"'run'"'"': 10} repos={'"'"'mwaskom'"'"': 4, '"'"'pallets'"'"': 3, '"'"'psf'"'"': 3} last_write_age=" || exit 1; $run no-such.jsonl | grep -q "^no cells yet; runner_alive=" && $run no-such.jsonl >/dev/null'
```

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check research/scripts` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 research/scripts/assay_watchdog.py research/scripts/summarize_wire_check.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check research/scripts` returns 0

## observation contract

The content assertions run both scripts on the cells of a real run. The hash and the line were taken from the old scripts on 2026-12-19. No confirmatory run may be going on while the third runs, because the watchdog looks for one.

## rules

- 12: `read_rows` reads a cells file in one place; each script had its own copy.
- 14: a section of the summary, a line and a reason to halt are each one function.
- 16: what is known of a sweep is a Struct; the two rates are worked out from its counts.

## done criteria

No function of the two files reads a health from a dict.

## notes

The watchdog looks for the runner by the command the usage gives, `python research/scripts/assay_swebench_confirmatory`. The two smoke scripts start it as a module, which the pattern does not find. It does not find it today, and the card leaves it.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept.
