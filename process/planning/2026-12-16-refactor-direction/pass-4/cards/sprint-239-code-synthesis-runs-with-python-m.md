---
id: 239
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 239 — `python -m examples.code_synthesis` writes code

## scope

`examples/code_synthesis/command_line.py` is created with the example's flag, `--task`, and `main()`. `examples/code_synthesis/__main__.py` calls it. The record of the inner run stands beside the outer one, under its name with `_inner` added.

## prerequisites

- 006, 008, 010 (create the shared command line, prompts and Responders)
- 237 (creates the task and the stand-in writer)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-4/DECK-shared.md`, "What the examples call"
- `examples/code_synthesis/topology.py` and `examples/code_synthesis/ci_configuration.py`, as cards 236 and 237 create them
- `src/substrate/examples/spec_references/walkthrough.py`, `_run_r3`

## signal contract

### Emits

- no tag of the vocabulary; the events are those of the example

### Consumes

- the files under `context_files`

### Invariants

- The writer keeps the setting of the old walkthrough, at most 1,024 tokens.

## artifact contract

### Files created

- `examples/code_synthesis/command_line.py`
- `examples/code_synthesis/__main__.py`

### Files modified

- none

### Edits

**`examples/code_synthesis/command_line.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The flags of code synthesis, and its run from the command line."""

from __future__ import annotations

from argparse import ArgumentParser
from collections.abc import Sequence

from jinja2 import Environment

from examples.command_line import model_flags, run_example
from examples.prompts import prompt_environment
from examples.responders import model_responder
from substrate.models.model_call import Responder

from .ci_configuration import TASK, stand_in_writer
from .topology import CodeSynthesis

MAX_TOKENS = 1024


def _parser() -> ArgumentParser:
    parser = ArgumentParser(
        prog="python -m examples.code_synthesis",
        description=(
            "Writes code and checks each declaration while the rest is written. The writing has "
            "a record of its own, beside the first, whose name ends in _inner."
        ),
        parents=[model_flags()],
    )
    parser.add_argument("--task", default=TASK, help="what to write; %(default)s")
    return parser


def _model_writer(model: str, prompts: Environment) -> Responder:
    system = prompts.get_template("writer_system.j2").render()
    return model_responder(model, system=system, max_tokens=MAX_TOKENS)


def main(argv: Sequence[str] | None = None) -> int:
    arguments = _parser().parse_args(argv)
    model, root = arguments.model, arguments.root
    prompts = prompt_environment("examples.code_synthesis")
    synthesis = CodeSynthesis(
        arguments.task,
        writer=stand_in_writer() if model is None else _model_writer(model, prompts),
        prompts=prompts,
        inner_record=root.with_name(f"{root.name}_inner"),
        deterministic=model is None,
    )
    return run_example(synthesis.run(root))
```

**`examples/code_synthesis/__main__.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Runs code synthesis: `python -m examples.code_synthesis --help` lists its flags."""

import sys

from .command_line import main

sys.exit(main())
```

### Content assertions

- `sh -c 'uv run --locked --extra dev --python 3.12 python -m examples.code_synthesis --help | grep -q -- --task'`
- `sh -c 'd="$(mktemp -d)" && uv run --locked --extra dev --python 3.12 python -m examples.code_synthesis --root "$d/run" && test -d "$d/run_inner"'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check examples/code_synthesis` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check examples/code_synthesis` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001 examples/code_synthesis` returns 0
- `uv run --locked --extra dev --python 3.12 mypy examples/code_synthesis` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py` returns 0

## observation contract

Card 240 observes the command, with the stand-in and with a live model.

## rules

- 12: the shared flags, run, prompts and Responder are called as they are.
- 18: the choice of a model and the places of both records are made here.

## done criteria

The command leaves two records side by side.

## notes

The count of failed Producers that `run_example` prints is that of the outer run. A model that cannot be reached fails a Producer of the inner one; then the outer record holds no `OuterArtifact`, and the inner one says why. `substrate narrate <root>_inner` tells it.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation is in the next card.
- [x] Two files, one concept.
