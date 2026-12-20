---
id: 006
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 006 — the examples share their flags and their run

## scope

The top-level package `examples/` is created with `command_line.py`, which holds the parent parser of the flags every example shares and the run of an example from the command line. `examples/__init__.py` lists the module.

## prerequisites

- none

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/PLAN-2026-12-16-refactor-direction-r4.md`, pass 4
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "The examples"
- `src/substrate/topology/run_result.py`
- `src/substrate/record/projections/narration.py`, `narration_summary`
- `src/substrate/bus/phase.py`

## signal contract

### Emits

- none; the module runs a Topology it is given and adds no event

### Consumes

- the files under `context_files`

### Invariants

- The module imports no `substrate.cli`.
- Standard output holds the place of the record and nothing else.

## artifact contract

### Files created

- `examples/__init__.py`
- `examples/command_line.py`

### Files modified

- none

### Edits

**`examples/__init__.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Example topologies and the modules they share, each imported by its own name."""

__all__ = ["command_line"]
```

**`examples/command_line.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The flags every example shares, and the run of an example from the command line."""

from __future__ import annotations

import asyncio
import sys
import uuid
from argparse import ArgumentParser, ArgumentTypeError
from collections.abc import Coroutine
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


def run_example(run: Coroutine[Any, Any, RunResult]) -> int:
    result = asyncio.run(run)
    print(result.record_root)
    print(_outcome(result), file=sys.stderr)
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
```

### Content assertions

- `uv run --locked --extra dev --python 3.12 python -c "from examples.command_line import model_flags, run_example, run_flags"`
- `sh -c '! grep -n "substrate.cli" examples/command_line.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check examples/__init__.py examples/command_line.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check examples/__init__.py examples/command_line.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001 examples/command_line.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy examples/command_line.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py` returns 0

## observation contract

Card 007 observes the module: what a finalised, a failed and a paused run print and return.

## rules

- 11: an example knows three functions; where a record goes, how a run ends a process and what is told of it are here.
- 12: `argparse` and its `parents=`, as the plan says; `narration_summary` counts the Producers; `Topology.run` makes the record.
- 14: `run_example` names its steps. An example without a model has no flag it would ignore, because `model_flags` is a parser of its own.
- 16, 19: `--root` is data from outside. The flag checks it where it enters, so a place that cannot be a folder is a usage error, with exit code 2, in every example.
- 18: the process, the clock of the run and standard output stay in this module; a `topology.py` sees none of them.

## done criteria

An example can take the shared flags from one parent parser and run itself into a record with one call.

## notes

`run_example` takes the coroutine of a run and not a Topology. So one function serves an ordinary run, `Debate(...).run(root)`, and an example's own coroutine that runs a Topology to its pause and resumes it.

The exit codes are those of `substrate run`: 0 finalised, 1 failed, 2 paused. They are written here because an example imports no `substrate.cli`. The folder `runs/<uuid>` is also that command's default.

A run whose model cannot be reached still finalises, with its Producer failed, so the count of failed Producers is told each time. The other three kinds of failure that `substrate run` counts, `InputBuildFailed`, `PredicateQuarantined` and `ProducerEmittedInvalidEvent`, are named when they occurred. They do not change the exit code, as in `substrate run` without `--strict`.

`_record_folder` looks at the folders above the place too, because a record cannot be made under a file either. argparse also exits with 2 for a usage error, the code of a paused run; the message on standard error tells the two apart.

mypy is given the module by name. Card 012 makes mypy read the folder.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation is in the next card.
- [x] Two files, one concept.
