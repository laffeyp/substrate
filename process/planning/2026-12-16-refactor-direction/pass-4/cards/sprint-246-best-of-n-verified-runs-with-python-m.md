---
id: 246
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 246 — `python -m examples.best_of_n_verified` answers a task

## scope

`examples/best_of_n_verified/command_line.py` is created with the example's flags, `--task`, `--candidates` and `--rounds`, and `main()`. `examples/best_of_n_verified/__main__.py` calls it. With `--model` the model drafts and verifies; without it the stand-in drafts and the check verifies.

## prerequisites

- 006, 008, 010 (create the shared command line, prompts and Responders)
- 244 (creates the task, the stand-in drafter and the check)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-4/DECK-shared.md`, "What the examples call"
- `examples/best_of_n_verified/topology.py`, `examples/best_of_n_verified/verification.py` and `examples/best_of_n_verified/ci_configuration.py`, as cards 242 to 244 create them

## signal contract

### Emits

- no tag of the vocabulary; the events are those of `BestOfNVerified`

### Consumes

- the files under `context_files`

### Invariants

- The defaults of `--candidates` and `--rounds` are those of the class.

## artifact contract

### Files created

- `examples/best_of_n_verified/command_line.py`
- `examples/best_of_n_verified/__main__.py`

### Files modified

- none

### Edits

**`examples/best_of_n_verified/command_line.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The flags of best-of-N verified, and its run from the command line."""

from __future__ import annotations

from argparse import ArgumentParser
from collections.abc import Sequence

from examples.command_line import model_flags, run_example
from examples.prompts import prompt_environment
from examples.responders import model_responder

from .ci_configuration import TASK, has_answer_six, stand_in_drafter
from .topology import BestOfNVerified
from .verification import verify_by_check, verify_by_model


def _parser() -> ArgumentParser:
    parser = ArgumentParser(
        prog="python -m examples.best_of_n_verified",
        description=(
            "Drafts several answers to a task and verifies each, until one passes. A model given "
            "with --model drafts and verifies; the stand-in is checked for the figure 6."
        ),
        parents=[model_flags()],
    )
    parser.add_argument("--task", default=TASK, help="what to answer; %(default)s")
    parser.add_argument(
        "--candidates", type=int, default=3, help="how many drafts a round has; %(default)s"
    )
    parser.add_argument(
        "--rounds", type=int, default=2, help="how many rounds there are at most; %(default)s"
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = _parser()
    arguments = parser.parse_args(argv)
    prompts = prompt_environment("examples.best_of_n_verified")
    drafter, verify = stand_in_drafter(), verify_by_check(has_answer_six)
    if arguments.model is not None:
        drafter = model_responder(arguments.model)
        verify = verify_by_model(arguments.task, model_responder(arguments.model), prompts)
    try:
        best = BestOfNVerified(
            arguments.task,
            drafter=drafter,
            verify=verify,
            prompts=prompts,
            n=arguments.candidates,
            max_rounds=arguments.rounds,
            deterministic=arguments.model is None,
        )
    except ValueError as error:
        parser.error(str(error))
    return run_example(best.run(arguments.root))
```

**`examples/best_of_n_verified/__main__.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Runs best-of-N verified: `python -m examples.best_of_n_verified --help` lists its flags."""

import sys

from .command_line import main

sys.exit(main())
```

### Content assertions

- `sh -c 'uv run --locked --extra dev --python 3.12 python -m examples.best_of_n_verified --help | grep -q -- --candidates'`

### Command exit codes

- `sh -c 'uv run --locked --extra dev --python 3.12 python -m examples.best_of_n_verified --root "$(mktemp -d)/best"'` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check examples/best_of_n_verified` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check examples/best_of_n_verified` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001 examples/best_of_n_verified` returns 0
- `uv run --locked --extra dev --python 3.12 mypy examples/best_of_n_verified` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py` returns 0

## observation contract

Card 247 observes the command, with the stand-in and with a live model.

## rules

- 12: the shared flags, run, prompts and Responder are called as they are.
- 18: the choice of a model and of the way to verify is made here.
- 19: a number the Topology refuses is told to the user by the parser.

## done criteria

The command runs a task to `Solved` or `Exhausted`.

## notes

The stand-in's check looks for the figure 6, which fits only the default task. The description says so, because `--task` without `--model` is of little use.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation is in the next card.
- [x] Two files, one concept.
