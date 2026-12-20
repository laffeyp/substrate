---
id: 134
status: pending
phase: 4
pass_kind: functional
---

# Sprint 134 — `python -m examples.intel_asymmetry` runs the two analysts

## scope

`examples/intel_asymmetry/command_line.py` holds the flag `--rounds` beside the shared `--root` and `--model`, and its `main()`. `examples/intel_asymmetry/__main__.py` calls it.

## prerequisites

- 006 (creates `examples/command_line.py`)
- 133 (creates the stand-ins and the prompts)
- 145 (creates `examples/conversation/responders.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-4/DECK-shared.md`, "What the examples call"
- `examples/intel_asymmetry/topology.py`, as card 132 creates it
- `examples/intel_asymmetry/ci_configuration.py`, as card 133 creates it

## signal contract

### Emits

- none of its own

### Consumes

- the files under `context_files`

### Invariants

- Without `--model` no model is called.

## artifact contract

### Files created

- `examples/intel_asymmetry/command_line.py`
- `examples/intel_asymmetry/__main__.py`

### Files modified

- none

### Edits

**`examples/intel_asymmetry/command_line.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The flags of the two analysts, and their run from the command line."""

from __future__ import annotations

from argparse import ArgumentParser
from collections.abc import Sequence

from examples.command_line import model_flags, run_example
from examples.conversation.responders import speaker_responders
from substrate import RegistrationError

from .ci_configuration import PROMPTS, STAND_INS
from .topology import ROUNDS, IntelAsymmetry


def main(argv: Sequence[str] | None = None) -> int:
    parser = ArgumentParser(prog="python -m examples.intel_asymmetry", parents=[model_flags()])
    parser.add_argument("--rounds", type=int, default=ROUNDS, help="the turns each analyst takes")
    arguments = parser.parse_args(argv)
    try:
        analysts = IntelAsymmetry(
            *speaker_responders(arguments.model, STAND_INS),
            prompts=PROMPTS,
            rounds=arguments.rounds,
            deterministic=arguments.model is None,
        )
    except RegistrationError as error:
        parser.error(str(error))
    return run_example(analysts.run(arguments.root))
```

**`examples/intel_asymmetry/__main__.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Runs the two analysts: `python -m examples.intel_asymmetry`."""

import sys

from .command_line import main

sys.exit(main())
```

### Content assertions

- `sh -c 'd="$(mktemp -d)" && uv run --locked --extra dev --python 3.12 python -m examples.intel_asymmetry --root "$d/analysts" --rounds 1 | grep -q "/analysts$"'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check examples/intel_asymmetry` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check examples/intel_asymmetry` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001 examples/intel_asymmetry` returns 0
- `uv run --locked --extra dev --python 3.12 mypy examples/intel_asymmetry` returns 0

## observation contract

Card 135 observes the flags and the record of a run.

## rules

- 12: the shared parent parser, `speaker_responders` and `run_example` do all but the one flag.
- 14: the class is handed Responders, and no flag.
- 16: the default of the flag is the constant of `topology.py`.
- 18: this module is the edge; the Topology reads no flag.
- 19: a number of rounds the Topology refuses is told to the user by the parser, before a record is begun.

## done criteria

The two analysts run with `python -m examples.intel_asymmetry` and their own flag.

## notes

There is no `--topic`: what each analyst privately holds is evidence on this one question, and the question and the evidence are in the templates together.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation is in card 135.
- [x] Two files, one concept.
