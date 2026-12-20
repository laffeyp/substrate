---
id: 141
status: pending
phase: 4
pass_kind: functional
---

# Sprint 141 — `python -m examples.natural_conversation` runs the conversation

## scope

`examples/natural_conversation/command_line.py` holds the flags `--topic`, `--rounds` and `--bare` beside the shared `--root` and `--model`, and its `main()`. `examples/natural_conversation/__main__.py` calls it.

## prerequisites

- 006 (creates `examples/command_line.py`)
- 110 (creates the score command, which the second assertion runs)
- 140 (creates the stand-ins and the prompts)
- 145 (creates `examples/conversation/responders.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-4/DECK-shared.md`, "What the examples call"
- `examples/natural_conversation/topology.py`, as card 139 creates it
- `examples/natural_conversation/ci_configuration.py`, as card 140 creates it

## signal contract

### Emits

- none of its own

### Consumes

- the files under `context_files`

### Invariants

- Without `--model` no model is called.

## artifact contract

### Files created

- `examples/natural_conversation/command_line.py`
- `examples/natural_conversation/__main__.py`

### Files modified

- none

### Edits

**`examples/natural_conversation/command_line.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The flags of the natural conversation, and its run from the command line."""

from __future__ import annotations

from argparse import ArgumentParser
from collections.abc import Sequence

from examples.command_line import model_flags, run_example
from examples.conversation.responders import speaker_responders
from substrate import RegistrationError

from .ci_configuration import PROMPTS, STAND_INS
from .topology import INSTRUMENTS, ROUNDS, TOPIC, NaturalConversation


def main(argv: Sequence[str] | None = None) -> int:
    parser = ArgumentParser(prog="python -m examples.natural_conversation", parents=[model_flags()])
    parser.add_argument("--topic", default=TOPIC, help="what the two speakers talk about")
    parser.add_argument("--rounds", type=int, default=ROUNDS, help="the turns each speaker takes")
    parser.add_argument(
        "--bare",
        dest="instruments",
        action="store_const",
        const=(),
        default=INSTRUMENTS,
        help="run without the common ground, the repair cue and the grader",
    )
    arguments = parser.parse_args(argv)
    try:
        conversation = NaturalConversation(
            *speaker_responders(arguments.model, STAND_INS),
            prompts=PROMPTS,
            topic=arguments.topic,
            rounds=arguments.rounds,
            deterministic=arguments.model is None,
            instruments=arguments.instruments,
        )
    except RegistrationError as error:
        parser.error(str(error))
    return run_example(conversation.run(arguments.root))
```

**`examples/natural_conversation/__main__.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Runs the natural conversation: `python -m examples.natural_conversation`."""

import sys

from .command_line import main

sys.exit(main())
```

### Content assertions

- `sh -c 'd="$(mktemp -d)" && uv run --locked --extra dev --python 3.12 python -m examples.natural_conversation --root "$d/talk" --rounds 1 --bare | grep -q "/talk$"'`
- `sh -c 'd="$(mktemp -d)" && uv run --locked --extra dev --python 3.12 python -m examples.natural_conversation --root "$d/talk" && uv run --locked --extra dev --python 3.12 python -m examples.conversation.score "$d/talk" | grep -q "S2: mean="'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check examples/natural_conversation` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check examples/natural_conversation` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001 examples/natural_conversation` returns 0
- `uv run --locked --extra dev --python 3.12 mypy examples/natural_conversation` returns 0

## observation contract

Card 143 observes the flags and the record of a run.

## rules

- 12: the shared parent parser, `speaker_responders` and `run_example` do all but the three flags; argparse's `store_const` turns `--bare` into no instruments, so no boolean is carried.
- 14: the class is handed Responders and instruments, and no flag.
- 16: the defaults of the flags are the constants of `topology.py`.
- 18: this module is the edge; the Topology reads no flag.
- 19: a number of rounds the Topology refuses is told to the user by the parser, before a record is begun.

## done criteria

The conversation runs with `python -m examples.natural_conversation` and its own flags, and the score command reads its record.

## notes

The instruments are on by default, as in the configuration named `ci_mode`, and `--bare` bears the name of the other record.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation is in card 143.
- [x] Two files, one concept.
