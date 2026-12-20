---
id: 248
status: pending
phase: 5
pass_kind: functional
---

# Sprint 248 — two smoke runs read their cells from the record

## scope

`smoke_container_arm_n5.py` and `smoke_shim_under_load.py` start the confirmatory run with `run_confirmatory`, count with `Counter`, and read a cell's events with `one_segment`. Each step of a script becomes a function.

## prerequisites

- 239 (the helpers), 246 (the run they start)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `research/scripts/smoke_container_arm_n5.py`
- `research/scripts/smoke_shim_under_load.py`
- `research/scripts/utils.py`, as card 239 makes it

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Every variable of the environment stays, with its default, and each script gives the confirmatory run the settings it gives today.
- The cells file and the folder of records have the same names. A run that leaves no cells file ends the script with 1.
- The lines printed on standard error are the same.

## artifact contract

### Files created

- `research/tests/scripts/test_smoke_shim.py`

### Files modified

- `research/scripts/smoke_container_arm_n5.py`
- `research/scripts/smoke_shim_under_load.py`

### Edits

1. **`research/scripts/smoke_container_arm_n5.py`**. The docstring stays. Everything after it. New:

```python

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
    say(
        f"  attempted={len(rows)}  graded={graded}  passes={passes}  no_verdict={n_ungraded}"
    )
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
```

2. **`research/scripts/smoke_shim_under_load.py`**. The docstring stays. Everything after it. New:

```python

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
    out = Path(
        os.environ.get("SUBSTRATE_SMOKE_OUT", f"process/smokes/{int(time.time())}_smoke")
    )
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
```

3. **`research/tests/scripts/test_smoke_shim.py`**, new:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the line a smoke run prints of a cell, for each state its record can be in."""

from __future__ import annotations

import json

from research.scripts.smoke_shim_under_load import cell_line

STARTED = {"kind": "substrate.RunStarted", "t": 1000.0}
PATCH = {"kind": "SelectedPatch", "t": 1000.5}
FINALISED = {"kind": "substrate.RunFinalised", "t": 1002.0}


def _line(root, *events):
    (root / "events-000001.jsonl").write_text("".join(json.dumps(e) + "\n" for e in events))
    return cell_line({"case_id": "c1", "verdict": "pass", "root": str(root)})


def test_a_cell_is_told_by_its_events_and_the_time_of_its_run(tmp_path):
    line = _line(tmp_path, STARTED, PATCH, FINALISED)

    assert line == "  c1 verdict=      pass selected=1 usage=0 wall=2000ms"


def test_a_segment_without_the_start_of_the_run_has_no_time(tmp_path):
    line = _line(tmp_path, PATCH, FINALISED)

    assert line == "  c1 verdict=      pass selected=1 usage=0 wall=0ms"


def test_an_empty_segment_is_told_as_a_cell_without_events(tmp_path):
    assert _line(tmp_path) == "  c1 verdict=      pass selected=0 usage=0 wall=0ms"


def test_a_folder_without_a_segment_is_told_so(tmp_path):
    assert cell_line({"case_id": "c1", "root": str(tmp_path)}) == (
        f"  c1: no segments in {tmp_path}"
    )


def test_a_record_that_is_gone_is_told_so(tmp_path):
    assert cell_line({"case_id": "c1", "root": str(tmp_path / "gone")}) == "  c1: root absent"
```

4. The format:

```
uv run --locked --extra dev --python 3.12 ruff format research/scripts/smoke_container_arm_n5.py research/scripts/smoke_shim_under_load.py research/tests/scripts/test_smoke_shim.py
```

### Content assertions

- Both report a cell whose record is a real one, with a stand-in for the run they start:

```
uv run --locked --extra dev --python 3.12 python -c '
import contextlib, io, json, os, runpy, tempfile
from pathlib import Path
import research.scripts.utils as utils
record = Path("research/swebench/solver/records/ci_mode.record").resolve()
def leave_one_cell(settings):
    row = {"arm": "tool_loop_container", "case_id": "c1", "verdict": "pass", "reason": "", "root": str(record)}
    Path(settings["SWEBENCH_CELLS"]).write_text(json.dumps(row) + "\n")
utils.run_confirmatory = leave_one_cell
os.environ["SUBSTRATE_ARM_OUT"], os.environ["SUBSTRATE_SMOKE_OUT"] = tempfile.mkdtemp(), tempfile.mkdtemp()
for name, told in (
    ("smoke_container_arm_n5", "attempted=1  graded=1  passes=1  no_verdict=0"),
    ("smoke_shim_under_load", "c1 verdict=      pass selected="),
):
    printed = io.StringIO()
    with contextlib.redirect_stderr(printed):
        runpy.run_path(f"research/scripts/{name}.py", run_name="__main__")
    assert told in printed.getvalue(), printed.getvalue()
'
```

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check research/scripts` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 research/scripts/smoke_container_arm_n5.py research/scripts/smoke_shim_under_load.py research/tests/scripts/test_smoke_shim.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check research/scripts research/tests/scripts` returns 0
- `uv run --locked --extra dev --python 3.12 pytest research/tests/scripts` returns 0

## observation contract

The content assertion runs both scripts on a committed record. A whole run needs a model and Docker, and belongs to a person.

## rules

- 12: `one_segment`, `read_rows`, `Counter` and the shared `run_confirmatory` do what each script did by hand. `_env` had a refusal for a variable without a default, and each was given one.
- 14: starting the run, reporting it and the line of a cell are each one function.
- 18: the environment is read in `main`, where it was read when the module loaded.

## done criteria

Neither script opens a file of a record by itself.

## notes

A record of more than one segment is read in one of them alone, whichever the folder names first, so what stands in another is not counted. That looks like a fault, and it is what both scripts do today, so it stays; `read_record` would read them all. A segment that does not hold the start of the run gives `wall=0ms`, and an empty one is told as a cell without events, both as today.

A row whose `reason` is null is counted under `None`, as today.

The texts of the two findings about rate limits cite a sprint. They are what the script prints, not a description of the module, and they stay.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two scripts and a test, one concept.
