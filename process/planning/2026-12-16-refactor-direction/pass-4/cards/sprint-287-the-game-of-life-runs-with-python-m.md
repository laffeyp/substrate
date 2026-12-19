---
id: 287
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 287 — `python -m examples.game_of_life` runs a game

## scope

`examples/game_of_life/command_line.py` is created with the example's two flags, `--pattern` and `--generations`, and `main()`. `examples/game_of_life/__main__.py` calls it, so the example runs with `python -m examples.game_of_life`.

## prerequisites

- 006 (creates `run_flags` and `run_example`)
- 283 (creates `examples/game_of_life/topology.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "The examples"
- `process/planning/2026-12-16-refactor-direction/pass-4/DECK-shared.md`, "`examples/command_line.py`"
- `examples/command_line.py`, as card 006 creates it
- `examples/game_of_life/topology.py` and `examples/game_of_life/grid.py`, as cards 283 and 281 create them

## signal contract

### Emits

- no tag of the vocabulary; the events are those of `GameOfLife`

### Consumes

- the files under `context_files`

### Invariants

- The example has no `--model`, because it calls none.

## artifact contract

### Files created

- `examples/game_of_life/command_line.py`
- `examples/game_of_life/__main__.py`

### Files modified

- none

### Edits

**`examples/game_of_life/command_line.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The flags of the Game of Life, and its run from the command line."""

from __future__ import annotations

from argparse import ArgumentParser
from collections.abc import Sequence

from examples.command_line import run_example, run_flags

from .grid import BLINKER, GLIDER
from .topology import GameOfLife

PATTERNS = {"blinker": BLINKER, "glider": GLIDER}


def _parser() -> ArgumentParser:
    parser = ArgumentParser(
        prog="python -m examples.game_of_life",
        description="Runs Conway's Game of Life and records every generation.",
        parents=[run_flags()],
    )
    parser.add_argument(
        "--pattern", choices=PATTERNS, default="blinker", help="the first grid; %(default)s"
    )
    parser.add_argument(
        "--generations",
        type=int,
        default=2,
        help="how many generations follow the first grid; %(default)s",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = _parser()
    arguments = parser.parse_args(argv)
    try:
        game = GameOfLife(PATTERNS[arguments.pattern], arguments.generations)
    except ValueError as error:
        parser.error(str(error))
    return run_example(game.run(arguments.root))
```

**`examples/game_of_life/__main__.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Runs the Game of Life: `python -m examples.game_of_life --help` lists its flags."""

import sys

from .command_line import main

sys.exit(main())
```

### Content assertions

- `sh -c 'uv run --locked --extra dev --python 3.12 python -m examples.game_of_life --help | grep -q -- --generations'`

### Command exit codes

- `sh -c 'uv run --locked --extra dev --python 3.12 python -m examples.game_of_life --pattern glider --generations 4 --root "$(mktemp -d)/glider"'` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check examples/game_of_life` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check examples/game_of_life` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001 examples/game_of_life` returns 0
- `uv run --locked --extra dev --python 3.12 mypy examples/game_of_life` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py` returns 0

## observation contract

Card 288 observes the command: the game it runs and what it refuses.

## rules

- 12: `run_flags` and `run_example` are the shared ones; `argparse` checks the choices and the number.
- 13: a name becomes a grid through a table.
- 18: the arguments are read here, and the Topology is handed values.
- 19: a number the Topology refuses is told to the user as a usage error, by the parser.

## done criteria

`python -m examples.game_of_life` runs the blinker over two generations, and each flag changes one of those two facts.

## notes

The defaults are those of the old function: the blinker, two generations.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation is in the next card.
- [x] Two files, one concept.
