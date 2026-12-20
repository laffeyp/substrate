---
id: 239
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 239 — what the research scripts share stands once

## scope

`research/scripts/utils.py` holds what several scripts write for themselves: the choice of instances across repositories (four times), the loop that solves and grades each (twice), the reading of a cells file that is continued (twice), the call of the confirmatory run from a smoke script (twice), and the reading of a segment of a cell's record there (twice). Cards 240 to 248 move the scripts to it.

## prerequisites

- 013 (`substrate_assays`), 221–226, 1146–1148, 228–229 (the assay modules as the scripts will find them)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `research/scripts/assay_container_run.py`, `assay_host_run.py`, `assay_matrix_run.py`, `assay_swebench_run.py`
- `research/scripts/bench_coding.py`, `assay_swebench_confirmatory.py`
- `research/scripts/smoke_container_arm_n5.py`, `smoke_shim_under_load.py`
- `research/swebench/confirmatory.py`, `interleave_by_repo`
- `research/swebench/harness.py`, `grade_patch`; `research/swebench/solver/firewall.py`, `firewall_check`
- `src/substrate_assays/assay_format.py`, `read_rows`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `across_repos` chooses the instances that `_pick_spanning_repos` chooses, in the same order.
- The lines printed for an instance, a failure and a score are the same, letter for letter.

## artifact contract

### Files created

- `research/scripts/utils.py`
- `research/tests/scripts/test_utils.py`

### Files modified

- none

### Edits

1. **`research/scripts/utils.py`**, new:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""What several research scripts share: instances, scores, a cells file, the confirmatory run."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from collections.abc import Callable, Iterable, Mapping
from pathlib import Path
from typing import Any, NamedTuple

from research.swebench.confirmatory import interleave_by_repo
from research.swebench.harness import grade_patch
from research.swebench.solver.firewall import firewall_check
from substrate_assays.assay_format import read_rows

LITE = "princeton-nlp/SWE-bench_Lite"

type Instance = dict[str, Any]
type CellKey = tuple[str, str, int]


class Score(NamedTuple):
    resolved: list[str]
    errors: list[tuple[str, str]]


class Pace(NamedTuple):
    per_minute: float
    minutes_left: float


def across_repos(instances: Iterable[Instance], count: int) -> list[Instance]:
    screened = [instance for instance in instances if firewall_check(instance)[0]]
    return interleave_by_repo(screened)[: max(count, 0)]


def find_instance(instances: Iterable[Instance], instance_id: str) -> Instance:
    return next(instance for instance in instances if instance["instance_id"] == instance_id)


def solve_and_grade_each(
    instances: Iterable[Instance], solve: Callable[[Instance], str], report_root: Path
) -> Score:
    score = Score(resolved=[], errors=[])
    for instance in instances:
        instance_id = instance["instance_id"]
        print(f"\n--- {instance_id} ({instance['repo']}) ---", flush=True)
        try:
            patch = solve(instance)
        except Exception as error:  # noqa: BLE001 — one instance's boundary: a failed solve is data, and the next is tried
            _keep_failure(score, instance_id, "solve", error)
            continue
        if not patch.strip():
            print("  no patch produced", flush=True)
            continue
        print(f"  patch {len(patch)}b; grading (Docker; slow)...", flush=True)
        try:
            is_resolved = grade_patch(
                instance_id, patch, report_root=report_root, dataset_name=LITE
            )
        except Exception as error:  # noqa: BLE001 — one instance's boundary: a failed grade is data, and the next is tried
            _keep_failure(score, instance_id, "grade", error)
            continue
        print(f"  resolved={is_resolved}", flush=True)
        if is_resolved:
            score.resolved.append(instance_id)
    return score


def _keep_failure(score: Score, instance_id: str, step: str, error: Exception) -> None:
    name = type(error).__name__
    print(f"  {step.upper()} FAILED: {name}: {str(error)[:140]}", flush=True)
    score.errors.append((instance_id, f"{step}: {name}"))


def print_score(title: str, settings: str, count: int, score: Score) -> None:
    print(f"\n==================== {title} ====================", flush=True)
    print(f"{settings} | instances={count} | errors={len(score.errors)}", flush=True)
    print(f"RESOLVED: {len(score.resolved)}/{count} -> {score.resolved}", flush=True)
    for instance_id, reason in score.errors:
        print(f"  err {instance_id}: {reason}", flush=True)


def rows_by_cell(cells: Path) -> dict[CellKey, dict[str, Any]]:
    if not cells.exists():
        return {}
    return {
        (str(row["arm"]), str(row["case_id"]), int(row["trial"])): row for row in read_rows(cells)
    }


def one_segment(record: Path) -> list[dict[str, Any]] | None:
    segments = list(record.glob("events*.jsonl"))
    return read_rows(segments[0]) if segments else None


def foreign_fingerprints(rows: Iterable[Mapping[str, Any]], fingerprint: str) -> set[str]:
    return {str(row["config_fp"]) for row in rows if row.get("config_fp")} - {fingerprint}


def append_row(cells: Path, row: Mapping[str, object]) -> None:
    with cells.open("a") as file:
        file.write(json.dumps(row) + "\n")


def pace(done: int, total: int, elapsed_seconds: float) -> Pace:
    per_second = done / max(1e-9, elapsed_seconds)
    return Pace(
        per_minute=per_second * 60, minutes_left=(total - done) / max(1e-9, per_second) / 60
    )


def say(text: str) -> None:
    print(text, flush=True, file=sys.stderr)


def run_confirmatory(settings: Mapping[str, str]) -> None:
    started = time.monotonic()
    try:
        subprocess.run(
            [sys.executable, "-m", "research.scripts.assay_swebench_confirmatory"],
            env={**os.environ, **settings},
            check=True,
        )
    except subprocess.CalledProcessError as error:
        say(f"runner failed (exit {error.returncode}); reading what landed anyway...")
    say(f"runner wall: {time.monotonic() - started:.1f}s")
```

2. **`research/tests/scripts/test_utils.py`**, new:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests what the research scripts share, without a model, a container or the network."""

from __future__ import annotations

from pathlib import Path

import pytest

from research.scripts.utils import (
    Score,
    across_repos,
    append_row,
    foreign_fingerprints,
    one_segment,
    pace,
    print_score,
    rows_by_cell,
    solve_and_grade_each,
)


def _instance(repo, number, *, is_leaking=False):
    tests = "src/a.py" if is_leaking else "tests/test_a.py"
    return {
        "instance_id": f"{repo}-{number}",
        "repo": repo,
        "patch": "+++ b/src/a.py\n",
        "test_patch": f"+++ b/{tests}\n",
        "FAIL_TO_PASS": ["tests/test_a.py::test_a"],
    }


def test_instances_are_taken_from_one_repository_after_another():
    instances = [_instance("b", 1), _instance("a", 1), _instance("a", 2), _instance("a", 3)]

    chosen = across_repos(instances, 3)

    assert [instance["instance_id"] for instance in chosen] == ["a-1", "b-1", "a-2"]


def test_an_instance_the_firewall_refuses_is_not_taken():
    instances = [_instance("a", 1, is_leaking=True), _instance("a", 2)]

    assert [instance["instance_id"] for instance in across_repos(instances, 5)] == ["a-2"]


def test_a_failed_solve_is_kept_and_an_empty_patch_is_not_graded(tmp_path, capsys):
    def solve(instance):
        if instance["instance_id"] == "a-1":
            raise RuntimeError("no container")
        return ""

    score = solve_and_grade_each([_instance("a", 1), _instance("a", 2)], solve, tmp_path)

    assert score == Score(resolved=[], errors=[("a-1", "solve: RuntimeError")])
    printed = capsys.readouterr().out
    assert "--- a-1 (a) ---\n  SOLVE FAILED: RuntimeError: no container\n" in printed
    assert "--- a-2 (a) ---\n  no patch produced\n" in printed


def test_a_score_names_what_resolved_and_what_failed(capsys):
    print_score("HOST-BACKEND SCORE", "model=m", 3, Score(["a-1"], [("a-2", "grade: OSError")]))

    assert capsys.readouterr().out == (
        "\n==================== HOST-BACKEND SCORE ====================\n"
        "model=m | instances=3 | errors=1\n"
        "RESOLVED: 1/3 -> ['a-1']\n"
        "  err a-2: grade: OSError\n"
    )


def test_a_cells_file_is_read_back_by_cell(tmp_path):
    cells = tmp_path / "cells.jsonl"
    row = {"arm": "full", "case_id": "c1", "trial": 0, "config_fp": "abc"}

    append_row(cells, row)

    assert rows_by_cell(cells) == {("full", "c1", 0): row}
    assert foreign_fingerprints([row, {"config_fp": None}], "def") == {"abc"}
    assert foreign_fingerprints([row], "abc") == set()


def test_a_cells_file_that_is_not_there_has_no_rows():
    assert rows_by_cell(Path("no-such-cells.jsonl")) == {}


def test_one_segment_of_a_record_is_read_and_no_other(tmp_path):
    for number in (1, 2):
        (tmp_path / f"events-00000{number}.jsonl").write_text('{"kind": "SelectedPatch"}\n')

    assert one_segment(tmp_path) == [{"kind": "SelectedPatch"}]


def test_a_record_without_a_segment_is_not_one_with_an_empty_segment(tmp_path):
    assert one_segment(tmp_path) is None

    (tmp_path / "events-000001.open.jsonl").touch()

    assert one_segment(tmp_path) == []


def test_the_pace_tells_the_time_that_is_left():
    per_minute, minutes_left = pace(done=10, total=40, elapsed_seconds=60.0)

    assert per_minute == pytest.approx(10.0)
    assert minutes_left == pytest.approx(3.0)
```

3. The format:

```
uv run --locked --extra dev --python 3.12 ruff format research/scripts/utils.py research/tests/scripts/test_utils.py
```

### Content assertions

- The repository's root is on the path of a script that is run by its file, from any folder:

```
sh -c 'root=$PWD; echo "import research.scripts.utils" > "${TMPDIR:-/tmp}/reaches_research.py"; cd / && uv run --project "$root" --locked --extra dev --python 3.12 python "${TMPDIR:-/tmp}/reaches_research.py"'
```

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check research` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 research/scripts/utils.py research/tests/scripts/test_utils.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check research` returns 0
- `uv run --locked --extra dev --python 3.12 pytest research/tests/scripts/test_utils.py tests/test_structure.py` returns 0

## observation contract

The tests run the loop with a solver that fails and one that gives nothing, and read what is printed.

## rules

- 7: a helper that several modules of one folder call is in that folder's `utils.py`, and its tests mirror the folder (rule 10).
- 12: `interleave_by_repo` takes the instances in turn, as the confirmatory run does, and `read_rows` reads the cells file.
- 19: the two catches stand at the boundary of one instance and say so.

## done criteria

Each helper stands once and has a test, but for `run_confirmatory`, `say` and `find_instance`, which run a process, print a line and take the first of an iterable.

## notes

The plan and the forms give `research/` no tree. Rule 7 gives the file its name and place, and rule 10 the folder of its test; `research/swebench/` gets a `utils.py` the same way.

Twelve of the sixteen scripts have a line that puts the repository's root on the path, and so have imports below it, each with a `noqa` for `E402`. The line is not needed: `uv run` installs the project so that its source is read in place, and one of the two folders it puts on the path is the root, because the wheel takes `example_topologies/` from there. The content assertion shows it from the folder `/`. Cards 240 to 249 take the line out of each script, and the `noqa`s with it.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One module and its test, one concept.
