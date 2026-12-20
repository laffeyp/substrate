---
id: 174
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 174 — `python -m examples.pair_coding` runs the pair

## scope

`command_line.py` and `__main__.py` are created in `examples/pair_coding/`. The command takes `--root`, `--model` and its own flags, `--task`, `--chunks` and `--file`.

## prerequisites

- 006, 010 (the shared flags, the run, and the Responder of a named model)
- 171 (the templates)
- 172 (the stand-ins)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `examples/command_line.py` and `examples/responders.py`, as cards 006 and 010 create them
- `examples/pair_coding/ci_configuration.py`, as card 172 creates it

## signal contract

### Emits

- `CodeChunk`, `Suggestion`, when the command is run

### Consumes

- the files under `context_files`

### Invariants

- Without `--model` no model is called.

## artifact contract

### Files created

- `examples/pair_coding/command_line.py`
- `examples/pair_coding/__main__.py`

### Files modified

- none

### Edits

**`examples/pair_coding/command_line.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The flags of pair coding, and its run from the command line."""

from __future__ import annotations

from argparse import ArgumentParser
from collections.abc import Sequence

from examples.command_line import model_flags, run_example
from examples.prompts import prompt_environment
from examples.responders import model_responder
from substrate.models.model_call import Responder

from .ci_configuration import DRIVER, NAVIGATOR
from .topology import PairCoding


def main(argv: Sequence[str] | None = None) -> int:
    parser = _parser()
    arguments = parser.parse_args(argv)
    prompts = prompt_environment("examples.pair_coding")
    driver, navigator = _responders(arguments.model)
    try:
        pair = PairCoding(
            arguments.task,
            driver=driver,
            navigator=navigator,
            prompts=prompts,
            chunks=arguments.chunks,
            file_path=arguments.file,
            deterministic=arguments.model is None,
        )
    except ValueError as error:
        parser.error(str(error))
    return run_example(pair.run(arguments.root))


def _parser() -> ArgumentParser:
    parser = ArgumentParser(
        prog="python -m examples.pair_coding",
        description="A driver writes a program in parts, and a navigator comments on each.",
        parents=[model_flags()],
    )
    parser.add_argument(
        "--task", default="write a function to validate an email", help="what the program does"
    )
    parser.add_argument("--chunks", type=int, default=3, help="how many parts the driver writes")
    parser.add_argument("--file", default="solution.py", help="the name of the program's file")
    return parser


def _responders(model: str | None) -> tuple[Responder, Responder]:
    if model is None:
        return DRIVER, NAVIGATOR
    responder = model_responder(model)
    return responder, responder
```

**`examples/pair_coding/__main__.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Runs pair coding as a command."""

import sys

from .command_line import main

sys.exit(main())
```

### Content assertions

- `sh -c 'uv run --locked --extra dev --python 3.12 python -m examples.pair_coding --help | grep -q -- "--chunks"'`

### Command exit codes

- `sh -c 'uv run --locked --extra dev --python 3.12 python -m examples.pair_coding --root "$(mktemp -d)/run" --chunks 2'` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check examples/pair_coding` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check examples/pair_coding` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001 examples/pair_coding` returns 0
- `uv run --locked --extra dev --python 3.12 mypy examples/pair_coding` returns 0

## observation contract

Card 176 observes the command.

## rules

- 11: `__main__.py` knows only `main`.
- 12: the parent parser, the run and the Responder are the shared ones.
- 14: `main` names its steps.
- 19: a number the class refuses is told as a usage error, with argparse's exit code 2, before anything runs.

## done criteria

The example runs with `python -m` and its own flags, with a stand-in and with a model.

## notes

The default task is that of the real-model test. `--file` names the file in the prompt and the events; nothing is written to it.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names the example's own events.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] A later card holds the observation.
- [x] Two files, one concept.
