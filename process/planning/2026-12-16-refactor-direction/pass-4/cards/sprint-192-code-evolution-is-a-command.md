---
id: 192
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 192 — `python -m examples.code_evolution` runs the search

## scope

`command_line.py` and `__main__.py` are created in `examples/code_evolution/`. The command takes `--root`, `--model` and its own flags, `--generations`, `--candidates`, `--elite-size` and `--patience`.

## prerequisites

- 006, 010 (the shared flags, the run, and the Responder of a named model)
- 187, 189 (the selection and the template)
- 190 (the task and the stand-in)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `examples/command_line.py` and `examples/responders.py`, as cards 006 and 010 create them
- `examples/code_evolution/ci_configuration.py`, as card 190 creates it
- `src/substrate/examples/code_evolution.py`, lines 276–280

## signal contract

### Emits

- the events of `CodeEvolution`, when the command is run

### Consumes

- the files under `context_files`

### Invariants

- Without `--model` no model is called.

## artifact contract

### Files created

- `examples/code_evolution/command_line.py`
- `examples/code_evolution/__main__.py`

### Files modified

- none

### Edits

**`examples/code_evolution/command_line.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The flags of code evolution, and its run from the command line."""

from __future__ import annotations

from argparse import ArgumentParser
from collections.abc import Sequence

from examples.command_line import model_flags, run_example
from examples.prompts import prompt_environment
from examples.responders import model_responder
from substrate.models.model_call import Responder

from .ci_configuration import MUTATOR, TASK
from .selection import Selection
from .topology import CodeEvolution


def main(argv: Sequence[str] | None = None) -> int:
    parser = _parser()
    arguments = parser.parse_args(argv)
    responder = _responder(arguments.model)
    prompts = prompt_environment("examples.code_evolution")
    try:
        selection = Selection(
            max_generations=arguments.generations,
            elite_size=arguments.elite_size,
            patience=arguments.patience,
        )
        evolution = CodeEvolution(
            TASK,
            responders=[responder],
            prompts=prompts,
            selection=selection,
            candidates=arguments.candidates,
            deterministic=arguments.model is None,
        )
    except ValueError as error:
        parser.error(str(error))
    return run_example(evolution.run(arguments.root))


def _parser() -> ArgumentParser:
    parser = ArgumentParser(
        prog="python -m examples.code_evolution",
        description="A model improves a program over generations; a gate and a cost judge it.",
        parents=[model_flags()],
    )
    parser.add_argument("--generations", type=int, default=4, help="the most generations there are")
    parser.add_argument("--candidates", type=int, default=4, help="the programs of a generation")
    parser.add_argument(
        "--elite-size", type=int, default=2, help="how many programs the next ones start from"
    )
    parser.add_argument(
        "--patience", type=int, default=3, help="how many generations may pass without progress"
    )
    return parser


def _responder(model: str | None) -> Responder:
    if model is None:
        return MUTATOR
    return model_responder(model, temperature=0.8, max_tokens=4096)
```

**`examples/code_evolution/__main__.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Runs code evolution as a command."""

import sys

from .command_line import main

sys.exit(main())
```

### Content assertions

- `sh -c 'uv run --locked --extra dev --python 3.12 python -m examples.code_evolution --help | grep -q -- "--generations"'`

### Command exit codes

- `sh -c 'uv run --locked --extra dev --python 3.12 python -m examples.code_evolution --root "$(mktemp -d)/run" --generations 1 --candidates 1'` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check examples/code_evolution` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check examples/code_evolution` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001 examples/code_evolution` returns 0
- `uv run --locked --extra dev --python 3.12 mypy examples/code_evolution` returns 0

## observation contract

Card 194 observes the command.

## rules

- 11: `__main__.py` knows only `main`.
- 12: the parent parser, the run and the Responder are the shared ones.
- 19: a number the two classes refuse is told as a usage error, with argparse's exit code 2, before anything runs.

## done criteria

The example runs with `python -m` and its own flags, with a stand-in and with a model.

## notes

The temperature and the cap on tokens are those of the old `walkthrough_responders`. One model answers for every candidate, and its temperature makes them differ. The class still takes several Responders and gives each slot its own.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names the example's own events.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] A later card holds the observation.
- [x] Two files, one concept.
