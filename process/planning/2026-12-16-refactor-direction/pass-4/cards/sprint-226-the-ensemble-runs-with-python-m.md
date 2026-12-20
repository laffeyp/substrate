---
id: 226
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 226 — `python -m examples.ensemble` asks the members

## scope

`examples/ensemble/command_line.py` is created with the example's flags, `--question`, `--quorum` and `--linger`, and `main()`. `examples/ensemble/__main__.py` calls it. With `--model` every Responder is that model; without it they are the stand-ins.

## prerequisites

- 006, 008, 010 (create the shared command line, prompts and Responders)
- 224 (creates the stand-in Responders)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-4/DECK-shared.md`, "What the examples call"
- `examples/ensemble/topology.py` and `examples/ensemble/ci_configuration.py`, as cards 223 and 224 create them
- `src/substrate/examples/spec_references/walkthrough.py`, `_run_r1`

## signal contract

### Emits

- no tag of the vocabulary; the events are those of `Ensemble`

### Consumes

- the files under `context_files`

### Invariants

- The members asked of a model keep the settings of the old walkthrough: temperature 0.9, at most 64 tokens, one short word.

## artifact contract

### Files created

- `examples/ensemble/command_line.py`
- `examples/ensemble/__main__.py`

### Files modified

- none

### Edits

**`examples/ensemble/command_line.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The flags of the ensemble, and its run from the command line."""

from __future__ import annotations

from argparse import ArgumentParser, Namespace
from collections.abc import Sequence

from jinja2 import Environment

from examples.command_line import model_flags, run_example
from examples.prompts import prompt_environment
from examples.responders import model_responder
from substrate.models.model_call import Responder

from .ci_configuration import QUESTION, stand_in_adjudicator, stand_in_members
from .topology import Ensemble

MAX_TOKENS = 64
MEMBER_TEMPERATURE = 0.9


def _parser() -> ArgumentParser:
    parser = ArgumentParser(
        prog="python -m examples.ensemble",
        description="Asks five members one question and lets an adjudicator pick an answer.",
        parents=[model_flags()],
    )
    parser.add_argument("--question", default=QUESTION, help="what is asked; %(default)s")
    parser.add_argument(
        "--quorum",
        type=int,
        default=3,
        help="how many answers start the adjudicator; %(default)s",
    )
    parser.add_argument(
        "--linger",
        type=float,
        default=0.0,
        help="seconds the last two members wait before they answer; %(default)s",
    )
    return parser


def _model_members(model: str, prompts: Environment) -> dict[str, Responder]:
    system = prompts.get_template("member_system.j2").render()
    return {
        name: model_responder(
            model, system=system, temperature=MEMBER_TEMPERATURE, max_tokens=MAX_TOKENS
        )
        for name in stand_in_members()
    }


def _ensemble(arguments: Namespace) -> Ensemble:
    prompts = prompt_environment("examples.ensemble")
    members, adjudicator = stand_in_members(), stand_in_adjudicator()
    if arguments.model is not None:
        members = _model_members(arguments.model, prompts)
        adjudicator = model_responder(arguments.model, max_tokens=MAX_TOKENS)
    return Ensemble(
        arguments.question,
        members=members,
        adjudicator=adjudicator,
        prompts=prompts,
        quorum=arguments.quorum,
        slow_members=frozenset(list(members)[-2:]),
        linger_seconds=arguments.linger,
        deterministic=arguments.model is None,
    )


def main(argv: Sequence[str] | None = None) -> int:
    parser = _parser()
    arguments = parser.parse_args(argv)
    try:
        ensemble = _ensemble(arguments)
    except ValueError as error:
        parser.error(str(error))
    return run_example(ensemble.run(arguments.root))
```

**`examples/ensemble/__main__.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Runs the ensemble: `python -m examples.ensemble --help` lists its flags."""

import sys

from .command_line import main

sys.exit(main())
```

### Content assertions

- `sh -c 'uv run --locked --extra dev --python 3.12 python -m examples.ensemble --help | grep -q -- --quorum'`

### Command exit codes

- `sh -c 'uv run --locked --extra dev --python 3.12 python -m examples.ensemble --root "$(mktemp -d)/ensemble"'` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check examples/ensemble` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check examples/ensemble` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001 examples/ensemble` returns 0
- `uv run --locked --extra dev --python 3.12 mypy examples/ensemble` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py` returns 0

## observation contract

Card 227 observes the command, with the stand-ins and with a live model.

## rules

- 12: `model_flags`, `run_example`, `prompt_environment` and `model_responder` are the shared ones.
- 16: the names of the members, and the question asked by default, are read from the CI configuration.
- 18: the choice of a model is made here, and the Topology is handed Responders.
- 19: a quorum the Topology refuses is told to the user as a usage error, by the parser.

## done criteria

`python -m examples.ensemble` runs, and `--linger 8` with a live model shows two members cancelled.

## notes

The old walkthrough asked one model for the members and a second for the adjudicator. `--model` names one model, as the plan says, and it takes both parts. The test with a live model in card 227 still uses two.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation is in the next card.
- [x] Two files, one concept.
