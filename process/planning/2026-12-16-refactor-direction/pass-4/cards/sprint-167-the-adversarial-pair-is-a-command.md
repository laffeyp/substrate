---
id: 167
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 167 — `python -m examples.adversarial_pair` runs the pair

## scope

`command_line.py` and `__main__.py` are created in `examples/adversarial_pair/`. The command takes `--root`, `--model` and its own flag, `--max-attempts`.

## prerequisites

- 006, 010 (the shared flags, the run, and the Responder of a named model)
- 008 (creates `examples/prompts.py`)
- 012 (puts `examples/` under the import contracts)
- 162, 163, 164 (the templates)
- 165 (the stand-ins)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `examples/command_line.py` and `examples/responders.py`, as cards 006 and 010 create them
- `examples/adversarial_pair/ci_configuration.py`, as card 165 creates it

## signal contract

### Emits

- `Artifact`, `Challenge`, when the command is run

### Consumes

- the files under `context_files`

### Invariants

- Without `--model` no model is called.

## artifact contract

### Files created

- `examples/adversarial_pair/command_line.py`
- `examples/adversarial_pair/__main__.py`

### Files modified

- none

### Edits

**`examples/adversarial_pair/command_line.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The flags of the adversarial pair, and its run from the command line."""

from __future__ import annotations

from argparse import ArgumentParser
from collections.abc import Sequence

from jinja2 import Environment

from examples.command_line import model_flags, run_example
from examples.prompts import prompt_environment
from examples.responders import model_responder
from substrate.models.model_call import Responder

from .ci_configuration import FINDER, WRITER
from .topology import AdversarialPair


def main(argv: Sequence[str] | None = None) -> int:
    parser = _parser()
    arguments = parser.parse_args(argv)
    prompts = prompt_environment("examples.adversarial_pair")
    writer, finder = _responders(arguments.model, prompts)
    try:
        pair = AdversarialPair(
            writer=writer,
            finder=finder,
            prompts=prompts,
            max_attempts=arguments.max_attempts,
            deterministic=arguments.model is None,
        )
    except ValueError as error:
        parser.error(str(error))
    return run_example(pair.run(arguments.root))


def _parser() -> ArgumentParser:
    parser = ArgumentParser(
        prog="python -m examples.adversarial_pair",
        description="A writer revises a short text after each flaw a finder names.",
        parents=[model_flags()],
    )
    parser.add_argument(
        "--max-attempts", type=int, default=3, help="how many times the writer revises"
    )
    return parser


def _responders(model: str | None, prompts: Environment) -> tuple[Responder, Responder]:
    if model is None:
        return WRITER, FINDER
    return (
        model_responder(model, system=prompts.get_template("writer_system.j2").render()),
        model_responder(model, system=prompts.get_template("finder_system.j2").render()),
    )
```

**`examples/adversarial_pair/__main__.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Runs the adversarial pair as a command."""

import sys

from .command_line import main

sys.exit(main())
```

### Content assertions

- `sh -c 'uv run --locked --extra dev --python 3.12 python -m examples.adversarial_pair --help | grep -q -- "--max-attempts"'`

### Command exit codes

- `sh -c 'uv run --locked --extra dev --python 3.12 python -m examples.adversarial_pair --root "$(mktemp -d)/run" --max-attempts 1'` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check examples/adversarial_pair` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check examples/adversarial_pair` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001 examples/adversarial_pair` returns 0
- `uv run --locked --extra dev --python 3.12 mypy examples/adversarial_pair` returns 0
- `uv run --locked --extra dev --python 3.12 lint-imports` returns 0

## observation contract

Card 169 observes the command.

## rules

- 11: `__main__.py` knows only `main`.
- 12: the parent parser, the run and the Responder are the shared ones.
- 14: `main` names its steps.
- 19: a number the class refuses is told as a usage error, with argparse's exit code 2, before anything runs.

## done criteria

The example runs with `python -m` and its own flag, with a stand-in and with a model.

## notes

`lint-imports` runs because this is the example's first import of the shared modules under the contract of card 012. Each of the two models gets its own system prompt, as the old walkthrough gave it.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names the example's own events.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] A later card holds the observation.
- [x] Two files, one concept.
