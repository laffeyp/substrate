---
id: 181
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 181 — `python -m examples.recursive_decomposition` runs the decomposition

## scope

`command_line.py` and `__main__.py` are created in `examples/recursive_decomposition/`. The command takes `--root`, `--model` and its own flags, `--task`, `--depth`, `--fanout` and `--depth-budget`.

## prerequisites

- 006, 010 (the shared flags, the run, and the Responder of a named model)
- 178 (the template)
- 179 (the stand-in)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `examples/command_line.py` and `examples/responders.py`, as cards 006 and 010 create them
- `examples/recursive_decomposition/ci_configuration.py`, as card 179 creates it

## signal contract

### Emits

- `SubtaskProposed`, `SolutionReached`, `DepthBudgetExceeded`, when the command is run

### Consumes

- the files under `context_files`

### Invariants

- Without `--model` no model is called.

## artifact contract

### Files created

- `examples/recursive_decomposition/command_line.py`
- `examples/recursive_decomposition/__main__.py`

### Files modified

- none

### Edits

**`examples/recursive_decomposition/command_line.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The flags of recursive decomposition, and its run from the command line."""

from __future__ import annotations

from argparse import ArgumentParser
from collections.abc import Sequence

from examples.command_line import model_flags, run_example
from examples.prompts import prompt_environment
from examples.responders import model_responder

from .ci_configuration import SOLVER
from .topology import RecursiveDecomposition


def main(argv: Sequence[str] | None = None) -> int:
    parser = _parser()
    arguments = parser.parse_args(argv)
    model = arguments.model
    solver = SOLVER if model is None else model_responder(model)
    prompts = prompt_environment("examples.recursive_decomposition")
    try:
        decomposition = RecursiveDecomposition(
            arguments.task,
            solver=solver,
            prompts=prompts,
            depth=arguments.depth,
            fanout=arguments.fanout,
            depth_budget=arguments.depth_budget,
            deterministic=model is None,
        )
    except ValueError as error:
        parser.error(str(error))
    return run_example(decomposition.run(arguments.root))


def _parser() -> ArgumentParser:
    parser = ArgumentParser(
        prog="python -m examples.recursive_decomposition",
        description="A task is cut into subtasks until each is small enough to solve.",
        parents=[model_flags()],
    )
    parser.add_argument("--task", default="build an auth feature", help="the task to cut up")
    parser.add_argument("--depth", type=int, default=2, help="the depth at which one is solved")
    parser.add_argument("--fanout", type=int, default=2, help="how many parts a task is cut into")
    parser.add_argument(
        "--depth-budget", type=int, default=4, help="the depth past which none is started"
    )
    return parser
```

**`examples/recursive_decomposition/__main__.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Runs recursive decomposition as a command."""

import sys

from .command_line import main

sys.exit(main())
```

### Content assertions

- `sh -c 'uv run --locked --extra dev --python 3.12 python -m examples.recursive_decomposition --help | grep -q -- "--depth-budget"'`

### Command exit codes

- `sh -c 'uv run --locked --extra dev --python 3.12 python -m examples.recursive_decomposition --root "$(mktemp -d)/run" --fanout 3'` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check examples/recursive_decomposition` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check examples/recursive_decomposition` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001 examples/recursive_decomposition` returns 0
- `uv run --locked --extra dev --python 3.12 mypy examples/recursive_decomposition` returns 0

## observation contract

Card 183 observes the command.

## rules

- 11: `__main__.py` knows only `main`.
- 12: the parent parser, the run and the Responder are the shared ones.
- 19: a number the class refuses is told as a usage error, with argparse's exit code 2, before anything runs.

## done criteria

The example runs with `python -m` and its own flags, with a stand-in and with a model.

## notes

The default task is that of the real-model test.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names the example's own events.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] A later card holds the observation.
- [x] Two files, one concept.
