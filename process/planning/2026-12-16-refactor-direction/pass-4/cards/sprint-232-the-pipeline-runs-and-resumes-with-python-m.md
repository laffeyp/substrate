---
id: 232
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 232 — `python -m examples.pipeline` runs to the pause, and resumes

## scope

`examples/pipeline/command_line.py` is created with the example's flags, `--rows` and `--override`, and `main()`. `examples/pipeline/__main__.py` calls it. Without `--override` the command runs the pipeline until it pauses; with it the command resumes the paused record and recovers the row it names, if that record is of a run that paused and the row was escalated.

## prerequisites

- 006, 008, 010 (create the shared command line, prompts and Responders)
- 228 (creates the system prompt)
- 230 (creates the rows, the faults and the stand-in Responder)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-4/DECK-shared.md`, "What the examples call"
- `examples/pipeline/topology.py` and `examples/pipeline/ci_configuration.py`, as cards 229 and 230 create them
- `src/substrate/examples/spec_references/walkthrough.py`, `_run_r2`

## signal contract

### Emits

- no tag of the vocabulary; the events are those of `Pipeline`

### Consumes

- the files under `context_files`

### Invariants

- A run that pauses exits with 2, as `substrate run` does.

## artifact contract

### Files created

- `examples/pipeline/command_line.py`
- `examples/pipeline/__main__.py`

### Files modified

- none

### Edits

**`examples/pipeline/command_line.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The flags of the pipeline, its run to the pause, and its resumption, from the command line."""

from __future__ import annotations

from argparse import ArgumentParser
from collections.abc import Sequence
from pathlib import Path
from typing import Any

from msgspec import convert

from examples.command_line import model_flags, run_example
from examples.prompts import prompt_environment
from examples.responders import model_responder
from substrate import TERMINATION_MATCHED, Decision, Initial, read_record
from substrate.models.model_call import Responder

from .ci_configuration import FAULTS, ROWS, stand_in_transformer
from .topology import OPERATOR, OperatorOverride, Pipeline, RetryExhausted

MAX_TOKENS = 64


def _parser() -> ArgumentParser:
    parser = ArgumentParser(
        prog="python -m examples.pipeline",
        description=(
            f"Transforms rows. Row {FAULTS.once} fails once, row {FAULTS.always} always, and row "
            f"{FAULTS.malformed} cannot be read. The run pauses until --override recovers a row."
        ),
        parents=[model_flags()],
    )
    parser.add_argument("--rows", nargs="+", default=ROWS, help="the text of each row")
    parser.add_argument(
        "--override",
        type=int,
        metavar="ROW",
        help="resume the paused run in --root and recover this row",
    )
    return parser


def _model_transformer(model: str) -> Responder:
    system = prompt_environment("examples.pipeline").get_template("transform_system.j2").render()
    return model_responder(model, system=system, max_tokens=MAX_TOKENS)


def _is_paused(events: Sequence[dict[str, Any]]) -> bool:
    if not events or events[-1]["kind"] != TERMINATION_MATCHED:
        return False
    return bool(events[-1]["payload"]["decision"] == Decision.PAUSE_AWAIT_INPUT)


def _waits_for(record_root: Path, row: int) -> bool:
    events = list(read_record(record_root, resolve_blobs=True))
    escalated = (event["payload"] for event in events if event["kind"] == RetryExhausted.__name__)
    return _is_paused(events) and row in [convert(e, RetryExhausted).row for e in escalated]


def main(argv: Sequence[str] | None = None) -> int:
    parser = _parser()
    arguments = parser.parse_args(argv)
    if arguments.override is not None and not _waits_for(arguments.root, arguments.override):
        parser.error(f"{arguments.root} holds no run that paused for row {arguments.override}")
    model = arguments.model
    pipeline = Pipeline(
        arguments.rows,
        transformer=stand_in_transformer() if model is None else _model_transformer(model),
        faults=FAULTS,
        deterministic=model is None,
    )
    if arguments.override is None:
        return run_example(pipeline.run(arguments.root, persistent=True))
    override = OperatorOverride(row=arguments.override, note="approved on the command line")
    return run_example(pipeline.resume(arguments.root, Initial(OPERATOR, override)))
```

**`examples/pipeline/__main__.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Runs the pipeline: `python -m examples.pipeline --help` lists its flags."""

import sys

from .command_line import main

sys.exit(main())
```

### Content assertions

- `sh -c 'uv run --locked --extra dev --python 3.12 python -m examples.pipeline --help | grep -q -- --override'`
- The command pauses with 2 and resumes with 0, in two processes:

```
sh -c 'd="$(mktemp -d)/pipeline"
uv run --locked --extra dev --python 3.12 python -m examples.pipeline --root "$d"; test $? -eq 2 &&
uv run --locked --extra dev --python 3.12 python -m examples.pipeline --root "$d" --override 2'
```

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check examples/pipeline` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check examples/pipeline` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001 examples/pipeline` returns 0
- `uv run --locked --extra dev --python 3.12 mypy examples/pipeline` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py` returns 0

## observation contract

Card 233 observes the command, with the stand-in and with a live model.

## rules

- 12: `run_example` runs either coroutine, and argparse reports the usage error.
- 18: the choice of a model is made here, and the Topology is handed a Responder.
- 19: the record is read before anything runs, and an override is refused unless the run in it paused and the row was escalated. A finished run, an empty folder and a row that was sound are usage errors, and the record is left as it was.

## done criteria

The run and its resumption are two commands on one record.

## notes

The old walkthrough paused and resumed in one process. The example shows more with two: the second command reads the paused run back from its record. `DECK-shared.md` allows a coroutine that does both, and the CI configuration is one.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation is in the next card.
- [x] Two files, one concept.
