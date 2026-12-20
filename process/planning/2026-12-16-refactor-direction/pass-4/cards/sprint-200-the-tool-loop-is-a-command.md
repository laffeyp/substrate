---
id: 200
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 200 — `python -m examples.tool_loop` runs the loop

## scope

`command_line.py` and `__main__.py` are created in `examples/tool_loop/`. The command takes `--root`, `--model` and its own flags, `--task` and `--max-steps`.

## prerequisites

- 006, 010 (the shared flags, the run, and the Responder of a named model)
- 198 (the task and the stand-in)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `examples/command_line.py` and `examples/responders.py`, as cards 006 and 010 create them
- `examples/tool_loop/ci_configuration.py`, as card 198 creates it
- `src/substrate/examples/tool_loop/calculator.py`, lines 23, 24 and 54–57

## signal contract

### Emits

- `ToolCall`, `ToolResult`, `FinalAnswer`, when the command is run

### Consumes

- the files under `context_files`

### Invariants

- Without `--model` no model is called.

## artifact contract

### Files created

- `examples/tool_loop/command_line.py`
- `examples/tool_loop/__main__.py`

### Files modified

- none

### Edits

**`examples/tool_loop/command_line.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The flags of the calculator's tool loop, and its run from the command line."""

from __future__ import annotations

from argparse import ArgumentParser
from collections.abc import Sequence

from examples.command_line import model_flags, run_example
from examples.responders import model_responder

from .ci_configuration import TASK, scripted_model
from .topology import ToolLoop


def main(argv: Sequence[str] | None = None) -> int:
    parser = _parser()
    arguments = parser.parse_args(argv)
    model = scripted_model() if arguments.model is None else model_responder(arguments.model)
    try:
        loop = ToolLoop(
            arguments.task,
            model=model,
            max_steps=arguments.max_steps,
            deterministic=arguments.model is None,
        )
    except ValueError as error:
        parser.error(str(error))
    return run_example(loop.run(arguments.root))


def _parser() -> ArgumentParser:
    parser = ArgumentParser(
        prog="python -m examples.tool_loop",
        description="A model works out a sum with the tools of a calculator.",
        parents=[model_flags()],
    )
    parser.add_argument(
        "--task", default=TASK, help="what the model is asked; the stand-in knows only the default"
    )
    parser.add_argument("--max-steps", type=int, default=4, help="the most tool calls there are")
    return parser
```

**`examples/tool_loop/__main__.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Runs the calculator's tool loop as a command."""

import sys

from .command_line import main

sys.exit(main())
```

### Content assertions

- `sh -c 'uv run --locked --extra dev --python 3.12 python -m examples.tool_loop --help | grep -q -- "--max-steps"'`

### Command exit codes

- `sh -c 'uv run --locked --extra dev --python 3.12 python -m examples.tool_loop --root "$(mktemp -d)/run"'` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check examples/tool_loop` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check examples/tool_loop` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001 examples/tool_loop` returns 0
- `uv run --locked --extra dev --python 3.12 mypy examples/tool_loop` returns 0

## observation contract

Card 202 observes the command.

## rules

- 11: `__main__.py` knows only `main`.
- 12: the parent parser, the run and the Responder are the shared ones.
- 19: a number the class refuses is told as a usage error, with argparse's exit code 2, before anything runs.

## done criteria

The example runs with `python -m` and its own flags, with a stand-in and with a model.

## notes

This is the real-model walkthrough the plan asks of `walkthrough_model_step` and its two constants. `--model` takes the place of `WALKTHROUGH_MODEL` and `TASK` that of `WALKTHROUGH_TASK`, which asked for nothing: "Use the available tools to help."

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names the library's events.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] A later card holds the observation.
- [x] Two files, one concept.
