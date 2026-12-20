# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The flags every example shares, and the run of an example from the command line."""

from __future__ import annotations

import asyncio
import sys
import uuid
from argparse import ArgumentParser, ArgumentTypeError
from collections.abc import Callable, Coroutine, Iterable
from pathlib import Path
from typing import Any

from substrate import RunResult, RunStatus, narration_summary

EXIT_CODES = {RunStatus.FINALISED: 0, RunStatus.FAILED: 1, RunStatus.PAUSED: 2}


def run_flags() -> ArgumentParser:
    parser = ArgumentParser(add_help=False)
    parser.add_argument(
        "--root",
        type=_record_folder,
        default=Path("runs") / str(uuid.uuid4()),
        help="the folder of the run record; a new one under runs/ if left out",
    )
    return parser


def model_flags() -> ArgumentParser:
    parser = ArgumentParser(add_help=False, parents=[run_flags()])
    parser.add_argument(
        "--model",
        help="the Ollama model that answers, such as llama3.2:1b; a stand-in if left out",
    )
    return parser


def _nothing_more(_record: Path) -> Iterable[str]:
    return ()


def run_example(
    run: Coroutine[Any, Any, RunResult],
    report: Callable[[Path], Iterable[str]] = _nothing_more,
) -> int:
    result = asyncio.run(run)
    print(result.record_root)
    print(_outcome(result), file=sys.stderr)
    for line in report(Path(result.record_root)):
        print(f"  {line}", file=sys.stderr)
    return EXIT_CODES[result.status]


def _record_folder(text: str) -> Path:
    folder = Path(text)
    for place in (folder, *folder.parents):
        if place.exists() and not place.is_dir():
            raise ArgumentTypeError(f"{place} is not a folder")
    return folder


def _outcome(result: RunResult) -> str:
    summary = narration_summary(result.record_root)
    other_failures = {
        "InputBuildFailed": summary.input_build_failures,
        "PredicateQuarantined": summary.predicate_quarantines,
        "ProducerEmittedInvalidEvent": summary.invalid_emissions,
    }
    told = [
        f"{result.status} in {result.elapsed_seconds:.1f} s",
        f"{summary.producers_failed} of {summary.producers_started} Producers failed",
        *(f"{count} {kind}" for kind, count in other_failures.items() if count),
    ]
    return ", ".join(told)
