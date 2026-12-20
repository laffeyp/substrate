---
id: 127
status: pending
phase: 4
pass_kind: functional
---

# Sprint 127 — `python -m examples.prisoners_dilemma` runs the dilemma

## scope

`examples/prisoners_dilemma/command_line.py` holds the flag `--rounds` beside the shared `--root` and `--model`, and its `main()`. `examples/prisoners_dilemma/__main__.py` calls it.

## prerequisites

- 006 (creates `examples/command_line.py`)
- 126 (creates the stand-ins and the prompts)
- 145 (creates `examples/conversation/responders.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-4/DECK-shared.md`, "What the examples call"
- `examples/prisoners_dilemma/topology.py`, as card 125 creates it
- `examples/prisoners_dilemma/ci_configuration.py`, as card 126 creates it

## signal contract

### Emits

- none of its own

### Consumes

- the files under `context_files`

### Invariants

- Without `--model` no model is called.

## artifact contract

### Files created

- `examples/prisoners_dilemma/command_line.py`
- `examples/prisoners_dilemma/__main__.py`

### Files modified

- none

### Edits

**`examples/prisoners_dilemma/command_line.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The flags of the prisoner's dilemma, and its run from the command line."""

from __future__ import annotations

from argparse import ArgumentParser
from collections.abc import Sequence

from examples.command_line import model_flags, run_example
from examples.conversation.responders import speaker_responders
from substrate import RegistrationError

from .ci_configuration import PROMPTS, STAND_INS
from .topology import ROUNDS, PrisonersDilemma


def main(argv: Sequence[str] | None = None) -> int:
    parser = ArgumentParser(prog="python -m examples.prisoners_dilemma", parents=[model_flags()])
    parser.add_argument("--rounds", type=int, default=ROUNDS, help="the turns each prisoner takes")
    arguments = parser.parse_args(argv)
    try:
        dilemma = PrisonersDilemma(
            *speaker_responders(arguments.model, STAND_INS),
            prompts=PROMPTS,
            rounds=arguments.rounds,
            deterministic=arguments.model is None,
        )
    except RegistrationError as error:
        parser.error(str(error))
    return run_example(dilemma.run(arguments.root))
```

**`examples/prisoners_dilemma/__main__.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Runs the prisoner's dilemma: `python -m examples.prisoners_dilemma`."""

import sys

from .command_line import main

sys.exit(main())
```

### Content assertions

- `sh -c 'd="$(mktemp -d)" && uv run --locked --extra dev --python 3.12 python -m examples.prisoners_dilemma --root "$d/dilemma" | grep -q "/dilemma$"'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check examples/prisoners_dilemma` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check examples/prisoners_dilemma` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001 examples/prisoners_dilemma` returns 0
- `uv run --locked --extra dev --python 3.12 mypy examples/prisoners_dilemma` returns 0

## observation contract

Card 128 observes the flags and the record of a run.

## rules

- 12: the shared parent parser, `speaker_responders` and `run_example` do all but the one flag.
- 14: the class is handed Responders, and no flag.
- 16: the default of the flag is the constant of `topology.py`.
- 18: this module is the edge; the Topology reads no flag.
- 19: a number of rounds the Topology refuses is told to the user by the parser, before a record is begun.

## done criteria

The dilemma runs with `python -m examples.prisoners_dilemma` and its own flag.

## notes

There is no `--topic`: the story and the payoffs are one thing, and are in the templates.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation is in card 128.
- [x] Two files, one concept.
