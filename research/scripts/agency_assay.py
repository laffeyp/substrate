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
    parser.add_argument("--model", action="append", dest="models", required=True, help="repeatable")
    parser.add_argument("--task", default=AGENCY_SUITE[0].prompt, help="{workdir} is substituted")
    parser.add_argument("--max-steps", type=int, default=16)
    parser.add_argument("--max-tokens", type=int, default=8192)
    parser.add_argument("--timeout", type=float, default=240.0)
    parser.add_argument(
        "--think", action="store_true", help="enable thinking mode (reasoning models)"
    )
    parser.add_argument("--repeats", type=int, default=1, help="runs per model; n>1 prints RATES")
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
            model_step=model_step(responder, tools, task.prompt.replace("{workdir}", str(workdir))),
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
