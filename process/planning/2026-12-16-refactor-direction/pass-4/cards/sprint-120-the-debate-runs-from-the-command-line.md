---
id: 120
status: pending
phase: 4
pass_kind: functional
---

# Sprint 120 — `python -m examples.debate` runs the debate

## scope

`examples/debate/command_line.py` holds the debate's flags, `--topic` and `--rounds` beside the shared `--root` and `--model`, and its `main()`. `examples/debate/__main__.py` calls it.

## prerequisites

- 006 (creates `examples/command_line.py`)
- 012 (gives `lint-imports` the contract of the examples)
- 119 (creates the stand-ins and the prompts)
- 145 (creates `examples/conversation/responders.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-4/DECK-shared.md`, "What the examples call"
- `examples/debate/topology.py`, as card 118 creates it
- `examples/debate/ci_configuration.py`, as card 119 creates it

## signal contract

### Emits

- none of its own

### Consumes

- the files under `context_files`

### Invariants

- Without `--model` no model is called.

## artifact contract

### Files created

- `examples/debate/command_line.py`
- `examples/debate/__main__.py`

### Files modified

- none

### Edits

**`examples/debate/command_line.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The flags of the debate, and its run from the command line."""

from __future__ import annotations

from argparse import ArgumentParser
from collections.abc import Sequence

from examples.command_line import model_flags, run_example
from examples.conversation.responders import speaker_responders
from substrate import RegistrationError

from .ci_configuration import PROMPTS, STAND_INS
from .topology import ROUNDS, TOPIC, Debate


def main(argv: Sequence[str] | None = None) -> int:
    parser = ArgumentParser(prog="python -m examples.debate", parents=[model_flags()])
    parser.add_argument("--topic", default=TOPIC, help="the claim the two sides argue")
    parser.add_argument("--rounds", type=int, default=ROUNDS, help="the turns each side takes")
    arguments = parser.parse_args(argv)
    try:
        debate = Debate(
            *speaker_responders(arguments.model, STAND_INS),
            prompts=PROMPTS,
            topic=arguments.topic,
            rounds=arguments.rounds,
            deterministic=arguments.model is None,
        )
    except RegistrationError as error:
        parser.error(str(error))
    return run_example(debate.run(arguments.root))
```

**`examples/debate/__main__.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Runs the debate: `python -m examples.debate`."""

import sys

from .command_line import main

sys.exit(main())
```

### Content assertions

- `sh -c 'd="$(mktemp -d)" && uv run --locked --extra dev --python 3.12 python -m examples.debate --root "$d/debate" --rounds 1 | grep -q "/debate$"'`
- `sh -c 'uv run --locked --extra dev --python 3.12 python -m examples.debate --help | grep -q -- "--topic"'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check examples/debate` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check examples/debate` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001 examples/debate` returns 0
- `uv run --locked --extra dev --python 3.12 mypy examples/debate` returns 0
- `uv run --locked --extra dev --python 3.12 lint-imports` returns 0

## observation contract

Card 121 observes the flags and the record of a run.

## rules

- 12: the shared parent parser, `speaker_responders` and `run_example` do all but the two flags.
- 14: the class is handed Responders, and no flag.
- 16: the defaults of the flags are the constants of `topology.py`.
- 18: this module is the edge; the Topology reads no flag.
- 19: a number of rounds the Topology refuses is told to the user by the parser, before a record is begun.

## done criteria

The debate runs with `python -m examples.debate` and its own flags.

## notes

`lint-imports` runs because this is the first example under the contract of card 012 that imports `conversation/` and the three shared modules.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation is in card 121.
- [x] Two files, one concept.
