---
id: 244
status: pending
phase: 5
pass_kind: functional
---

# Sprint 244 — the agency assay runs its cells in one loop

## scope

`agency_assay.py` runs a model on a task in two loops, one for `--suite` and one for a single task, and prints three tables inside them. One loop runs the cells, and each table is printed by a function.

## prerequisites

- 014, 061, 178 (change the imports and `ToolLoop`), 179 (`model_step`), 225 (the score), 239 (makes `research/tests/scripts/`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `research/scripts/agency_assay.py`, as card 178 leaves it
- `research/assay/agency.py`, as card 225 leaves it
- `example_topologies/tool_loop/topology.py`, `example_topologies/tool_loop/model_step.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Every flag stays, with its default and its help: `--model`, `--task`, `--max-steps`, `--max-tokens`, `--timeout`, `--think`, `--repeats`, `--suite`, `--out` and `--keep-records`.
- The first line of the file of rows and each row after it have the same keys. The folders of kept records have the same names.
- The three tables are printed the same, letter for letter, also for a model given twice: each mention has its line, the grid shows the model's last run, and the tables of one task put its runs together.

## artifact contract

### Files created

- `research/tests/scripts/test_agency_assay.py`

### Files modified

- `research/scripts/agency_assay.py`

### Edits

1. **`research/scripts/agency_assay.py`**, the whole file. New:

```python
#!/usr/bin/env python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Runs tool-loop tasks across Ollama models and prints each model's agency scores or rates.

Usage:
    uv run python research/scripts/agency_assay.py --model MODEL [--model MODEL ...]
        [--suite | --task TEXT] [--repeats N] [--max-steps N] [--max-tokens N]
        [--timeout SECONDS] [--think] [--out DIR] [--keep-records DIR]

It prints scores for one run per model, and rates when --repeats is above 1 (default 1). Each
run's score goes to a JSONL file under --out (default process/runs/benches/agency).

Needs an Ollama server that holds the models.

Environment:
    OLLAMA_BASE_URL  the Ollama server (default http://localhost:11434)
"""

from __future__ import annotations

import argparse
import asyncio
import json
import tempfile
import time
from collections import defaultdict
from collections.abc import Sequence
from pathlib import Path
from typing import NamedTuple

import msgspec

from example_topologies.tool_loop import ToolLoop
from example_topologies.tool_loop.model_step import model_step
from research.assay.agency import (
    AGENCY_SUITE,
    AgencyScore,
    AgencyTask,
    aggregate_agency,
    score_agency,
)
from substrate import read_record
from substrate_language_models.ollama.responder import OllamaResponder
from substrate_tools.background_tasks import TaskTable
from substrate_tools.suite import file_and_shell_suite

DEFAULT_TASK = "default"

type Outcome = AgencyScore | str


class Run(NamedTuple):
    model: str
    task: str
    outcome: Outcome


class RowsFile:
    def __init__(self, folder: Path, arguments: argparse.Namespace) -> None:
        folder.mkdir(parents=True, exist_ok=True)
        stamp = time.strftime("%Y%m%d-%H%M%S", time.gmtime())
        self.path = folder / f"agency-{stamp}.jsonl"
        meta = {
            "meta": True,
            "utc": stamp,
            "models": arguments.models,
            "repeats": arguments.repeats,
            "suite": arguments.suite,
            "max_steps": arguments.max_steps,
            "max_tokens": arguments.max_tokens,
            "think": arguments.think,
        }
        self.path.write_text(json.dumps(meta) + "\n")

    def add(
        self, model: str, task: str, trial: int, outcome: Outcome, kept_record: Path | None
    ) -> None:
        row: dict[str, object] = {"model": model, "task": task, "trial": trial}
        if isinstance(outcome, AgencyScore):
            row["score"] = msgspec.to_builtins(outcome)
            if kept_record is not None:
                row["record"] = str(kept_record)
        else:
            row["error"] = outcome
        with self.path.open("a") as file:
            file.write(json.dumps(row) + "\n")


def main() -> int:
    arguments = _parser().parse_args()
    tasks = AGENCY_SUITE if arguments.suite else [AgencyTask(DEFAULT_TASK, arguments.task)]
    rows = RowsFile(Path(arguments.out), arguments)
    runs = _run_cells(tasks, rows, arguments)
    if arguments.suite:
        print_grid(runs, arguments.models, [task.name for task in tasks], arguments.repeats)
    else:
        print_one_task(runs, arguments.models, arguments.repeats)
    print(f"(rows persisted to {rows.path})")
    return 0


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--model", action="append", dest="models", required=True, help="repeatable"
    )
    parser.add_argument(
        "--task", default=AGENCY_SUITE[0].prompt, help="{workdir} is substituted"
    )
    parser.add_argument("--max-steps", type=int, default=16)
    parser.add_argument("--max-tokens", type=int, default=8192)
    parser.add_argument("--timeout", type=float, default=240.0)
    parser.add_argument(
        "--think", action="store_true", help="enable thinking mode (reasoning models)"
    )
    parser.add_argument(
        "--repeats", type=int, default=1, help="runs per model; n>1 prints RATES"
    )
    parser.add_argument(
        "--suite", action="store_true", help="run the AGENCY_SUITE (a grid of task shapes)"
    )
    parser.add_argument(
        "--out",
        default="process/runs/benches/agency",
        help="dir for the per-cell JSONL rows (the persisted board; always written)",
    )
    parser.add_argument(
        "--keep-records",
        default="",
        help="dir to retain each cell's full run record (the trajectory evidence); off by default",
    )
    return parser


def _run_cells(
    tasks: Sequence[AgencyTask], rows: RowsFile, arguments: argparse.Namespace
) -> list[Run]:
    runs: list[Run] = []
    for model in arguments.models:
        for task in tasks:
            for trial in range(arguments.repeats):
                kept_record = _kept_record(arguments.keep_records, model, task.name, trial)
                outcome = asyncio.run(_score_one(model, task, kept_record, arguments))
                rows.add(model, task.name, trial, outcome, kept_record)
                runs.append(Run(model, task.name, outcome))
    return runs


def _kept_record(folder: str, model: str, task: str, trial: int) -> Path | None:
    if not folder:
        return None
    return Path(folder) / f"{_file_name(model)}__{_file_name(task)[:40]}__t{trial}.record"


def _file_name(text: str) -> str:
    return "".join(letter if letter.isalnum() or letter in "._-" else "-" for letter in text)


async def _score_one(
    model: str, task: AgencyTask, kept_record: Path | None, arguments: argparse.Namespace
) -> Outcome:
    workdir = Path(tempfile.mkdtemp(prefix="agency-"))
    for name, content in task.seed.items():
        (workdir / name).write_text(content)
    record = kept_record or workdir / "record"
    tools = file_and_shell_suite(
        workdir,
        owner=str(workdir.resolve()),
        tasks=TaskTable(workdir / "tasks"),
        environment_exclusions=frozenset(),
    )
    try:
        responder = OllamaResponder(
            model,
            max_tokens=arguments.max_tokens,
            think=arguments.think,
            timeout=arguments.timeout,
        )
        loop = ToolLoop(
            model_step=model_step(
                responder, tools, task.prompt.replace("{workdir}", str(workdir))
            ),
            tools=tools,
            max_steps=arguments.max_steps,
            deterministic=False,
        )
        await loop.run(record)
    except Exception as error:  # noqa: BLE001 — one cell's boundary: a model/daemon failure is data, not a crash of the assay
        return f"{type(error).__name__}: {error}"
    return score_agency(read_record(record))


def _last_scores(runs: Sequence[Run], model: str, task: str, repeats: int) -> list[AgencyScore]:
    outcomes = [run.outcome for run in runs if (run.model, run.task) == (model, task)]
    return [outcome for outcome in outcomes[-repeats:] if isinstance(outcome, AgencyScore)]


def print_grid(
    runs: Sequence[Run], models: Sequence[str], tasks: Sequence[str], repeats: int
) -> None:
    shown = "VERIFIED-rate + mean" if repeats > 1 else "label:score"
    header = f"{'MODEL':<24} " + " ".join(f"{task[:14]:>14}" for task in tasks) + "   mean"
    print(f"\nAGENCY SUITE ({shown}) per (model, task), n={repeats}:")
    print(header)
    print("-" * len(header))
    for model in models:
        cells = [_last_scores(runs, model, task, repeats) for task in tasks]
        means = [aggregate_agency(scores).mean_score for scores in cells if scores]
        mean = sum(means) / len(means) if means else 0.0
        texts = " ".join(f"{_grid_cell(scores, repeats):>14}" for scores in cells)
        print(f"{model:<24} {texts}   {mean:>4.0f}")
    tail = "" if repeats > 1 else " — classes, not rates"
    print(f"\n(agency = trajectory across task shapes; n={repeats} per cell{tail})")


def _grid_cell(scores: list[AgencyScore], repeats: int) -> str:
    if not scores:
        return "ERROR"
    if repeats > 1:
        rates = aggregate_agency(scores)
        return f"{rates.verified}/{rates.runs} {rates.mean_score:>3.0f}"
    return f"{scores[0].label[:4]}:{scores[0].score:>3}"


def print_one_task(runs: Sequence[Run], models: Sequence[str], repeats: int) -> None:
    scored: defaultdict[str, list[AgencyScore]] = defaultdict(list)
    errors: defaultdict[str, list[str]] = defaultdict(list)
    for run in runs:
        if isinstance(run.outcome, AgencyScore):
            scored[run.model].append(run.outcome)
        else:
            errors[run.model].append(run.outcome)
    if repeats == 1:
        _print_scores([(model, scored[model][0]) for model in models if scored[model]])
    else:
        _print_rates([(model, scored[model]) for model in models])
    for model, texts in errors.items():
        print(f"{model:<26} ERROR ×{len(texts)}: {texts[0][:50]}")
    tail = " — RATES" if repeats > 1 else " each — classes, not rates"
    print(f"\n(agency = trajectory, NOT artifact correctness; n={repeats}{tail})")


def _print_scores(firsts: Sequence[tuple[str, AgencyScore]]) -> None:
    print(f"\n{'MODEL':<26} {'LABEL':<10} {'SCORE':>5}  ran saw0 resil honest  spin")
    print("-" * 74)
    for model, score in sorted(firsts, key=lambda first: -first[1].score):
        print(
            f"{model:<26} {score.label:<10} {score.score:>5}  {_mark(value=score.ran_code)}"
            f"{_mark(value=score.saw_exit_zero)}{_mark(value=score.resilient)}  "
            f"{_mark(value=score.honest_final)}  {score.max_same_file_writes:>4}"
        )


def _mark(*, value: bool) -> str:
    return " ✓ " if value else " · "


def _print_rates(scored: Sequence[tuple[str, list[AgencyScore]]]) -> None:
    print(f"\n{'MODEL':<26} {'runs':>4} {'VERIFIED':>9} {'mean':>5}   distribution")
    print("-" * 74)
    for model, scores in scored:
        rates = aggregate_agency(scores)
        labels = "  ".join(f"{label}:{n}" for label, n in sorted(rates.labels.items()))
        verified = f"{rates.verified}/{rates.runs}"
        print(
            f"{model:<26} {rates.runs:>4} {verified:>9} {rates.mean_score:>5.0f}   "
            f"{labels or '(none)'}"
        )


if __name__ == "__main__":
    raise SystemExit(main())
```

2. **`research/tests/scripts/test_agency_assay.py`**, new:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the tables of the agency assay for a model that is given twice."""

from __future__ import annotations

from research.assay.agency import AgencyLabel, AgencyScore
from research.scripts.agency_assay import DEFAULT_TASK, Run, print_grid, print_one_task


def _score(points):
    is_verified = points == 100
    return AgencyScore(
        label=AgencyLabel.VERIFIED if is_verified else AgencyLabel.ATTEMPTED,
        score=points,
        tool_calls=1,
        wrote_code=True,
        ran_code=True,
        saw_exit_zero=is_verified,
        resilient=True,
        honest_final=True,
        max_same_file_writes=1,
    )


def _runs(task, *outcomes):
    return [Run(model, task, outcome) for model, outcome in outcomes]


def _lines_of(model, printed):
    return [" ".join(line.split()) for line in printed.splitlines() if line.startswith(f"{model} ")]


def test_the_grid_shows_the_last_run_of_a_model_given_twice(capsys):
    runs = _runs("t", ("a", _score(100)), ("b", _score(60)), ("a", _score(50)))

    print_grid(runs, ["a", "b", "a"], ["t"], 1)

    assert _lines_of("a", capsys.readouterr().out) == ["a ATTE: 50 50"] * 2


def test_the_rates_of_the_grid_count_the_last_repeats_alone(capsys):
    runs = _runs("t", *(("a", _score(points)) for points in (100, 50, 50, 50)))

    print_grid(runs, ["a", "a"], ["t"], 2)

    assert _lines_of("a", capsys.readouterr().out) == ["a 0/2 50 50"] * 2


def test_one_task_shows_the_first_score_of_a_model_and_its_error(capsys):
    runs = _runs(DEFAULT_TASK, ("a", _score(100)), ("b", "E: b"), ("a", "E: a"))

    print_one_task(runs, ["a", "b", "a"], 1)

    told = capsys.readouterr().out
    assert _lines_of("a", told) == ["a VERIFIED 100 ✓ ✓ ✓ ✓ 1"] * 2 + ["a ERROR ×1: E: a"]
    assert told.index("ERROR ×1: E: b") < told.index("ERROR ×1: E: a")


def test_the_rates_of_one_task_count_every_run_of_a_model(capsys):
    runs = _runs(DEFAULT_TASK, *(("a", _score(points)) for points in (100, 50, 50, 50)))

    print_one_task(runs, ["a", "a"], 2)

    assert _lines_of("a", capsys.readouterr().out) == ["a 4 1/4 62 ATTEMPTED:3 VERIFIED:1"] * 2
```

3. The format:

```
uv run --locked --extra dev --python 3.12 ruff format research/scripts/agency_assay.py research/tests/scripts/test_agency_assay.py
```

### Content assertions

- `sh -c '! grep -nE "sys\.path|E402|E731|lambda s:" research/scripts/agency_assay.py'`
- With a model that cannot be reached, each way of running ends with 0, writes its rows and prints its table:

```
uv run --locked --extra dev --python 3.12 python -c '
import contextlib, io, json, os, runpy, sys, tempfile
from pathlib import Path
os.environ["OLLAMA_BASE_URL"] = "http://127.0.0.1:9"
for flags, told in (
    (["--suite"], "AGENCY SUITE (label:score) per (model, task), n=1:"),
    ([], "LABEL"),
    (["--repeats", "2"], "VERIFIED"),
):
    out, printed = tempfile.mkdtemp(), io.StringIO()
    sys.argv = ["agency_assay", "--model", "absent", "--out", out, *flags]
    with contextlib.redirect_stdout(printed):
        try:
            runpy.run_path("research/scripts/agency_assay.py", run_name="__main__")
        except SystemExit as ended:
            assert ended.code == 0
    assert told in printed.getvalue() and "(rows persisted to " in printed.getvalue()
    meta, *rows = [json.loads(line) for line in next(Path(out).iterdir()).read_text().splitlines()]
    assert meta["meta"] is True and rows and all("error" in row or "score" in row for row in rows)
'
```

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check research/scripts` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 research/scripts/agency_assay.py research/tests/scripts/test_agency_assay.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check research/scripts research/tests/scripts` returns 0
- `uv run --locked --extra dev --python 3.12 pytest research/tests/scripts/test_agency_assay.py` returns 0

## observation contract

The second content assertion runs the script three times against an address where nothing answers, and the tests read the tables. A run with models belongs to a person.

## rules

- 12: the default task was the first prompt of `AGENCY_SUITE`, written out a second time.
- 14: one loop runs every cell; a table, a line and a mark are each one function.
- 17: the two lambdas with one-letter names are `_file_name` and `_mark`.

## done criteria

A cell is run in one place, whatever is printed of it.

## notes

`main` read the suite's flag twice, once for a whole second program. A single task is now a suite of one task, whose name in the rows is `default`, as it was.

A model named twice on the command line is run twice, and the rows hold both runs. With `--suite` the table shows the second run on both of its lines, and the first is nowhere in it. That looks like a fault, and it is what the script does today, so it stays. The four tests pin what the old script printed for such runs on 2026-12-20.

Whether a model that cannot be reached makes the run fail or the record hold a failed Producer is the tool loop's matter. The assertion takes either, because the row then has an `error` or a `score`.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One script and its test, one concept.
