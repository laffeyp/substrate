---
id: 283
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 283 — the Game of Life is the class `GameOfLife`

## scope

`examples/game_of_life/topology.py` is created. It holds `GameOfLife`, a Topology that takes its first grid and a number of generations, with its three events and the bodies of its two Producers, on the forms of pass 3. The package's face names the class and the events.

## prerequisites

- 281 (creates the package and `grid.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "The examples"
- `process/planning/2026-12-16-refactor-direction/pass-4/CHUNKS.md`, "What holds in every group"
- `src/substrate/examples/game_of_life.py`
- `examples/game_of_life/grid.py` and `examples/game_of_life/__init__.py`, as card 281 creates them
- `src/substrate/view/view.py` and `src/substrate/view/standard.py`
- `tests/topology/test_run.py`, the pattern of a named Topology

## signal contract

### Emits

- no tag of the vocabulary; the example's own events are `Generation`, `CellTick` and `CellNext`, with the fields they have today

### Consumes

- the files under `context_files`

### Invariants

- The Producers are `world` and `cell`, and the Triggers `cell-on-cell-tick` and `world-on-cell-next`, as today.
- Each cell of a generation is computed by a Producer instance of its own.
- The module reads no file, no clock and no environment.

## artifact contract

### Files created

- `examples/game_of_life/topology.py`

### Files modified

- `examples/game_of_life/__init__.py`

### Edits

**`examples/game_of_life/topology.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Conway's Game of Life, where each cell of a generation is computed by its own Producer."""

from __future__ import annotations

from collections.abc import AsyncIterator, Iterable
from itertools import groupby
from operator import attrgetter

import msgspec
from msgspec import Struct

from substrate import (
    Ctx,
    Event,
    Initial,
    Predicate,
    Producer,
    Topology,
    Trigger,
    View,
    ViewName,
    any_of,
    kind_buffer,
    kind_count,
    quiescence,
    threshold_count,
)

from .grid import Grid, is_rectangular, next_state, patch_around


class Generation(Struct, frozen=True):
    tick: int
    grid: Grid


class CellTick(Struct, frozen=True):
    tick: int
    row: int
    col: int


class Neighborhood(Struct, frozen=True):
    tick: int
    row: int
    col: int
    patch: Grid


class CellNext(Struct, frozen=True):
    tick: int
    row: int
    col: int
    alive: int


async def world(generation: Generation) -> AsyncIterator[Generation | CellTick]:
    yield generation
    for row, states in enumerate(generation.grid):
        for col in range(len(states)):
            yield CellTick(tick=generation.tick, row=row, col=col)


async def cell(around: Neighborhood) -> AsyncIterator[CellNext]:
    yield CellNext(tick=around.tick, row=around.row, col=around.col, alive=next_state(around.patch))


def _grid_in(_previous: Grid, event: Event) -> Grid:
    return msgspec.convert(event.payload, Generation).grid


def _grid_of(cells: Iterable[CellNext]) -> Grid:
    in_order = sorted(cells, key=attrgetter("row", "col"))
    return tuple(
        tuple(computed.alive for computed in row)
        for _, row in groupby(in_order, key=attrgetter("row"))
    )


class GameOfLife(Topology):
    def __init__(self, first: Grid, generations: int) -> None:
        if not is_rectangular(first):
            raise ValueError("the first grid must be rectangular and hold at least one cell")
        if generations < 0:
            raise ValueError(f"the number of generations cannot be negative: {generations}")
        cell_count = len(first) * len(first[0])
        the_world = Producer(world, (Generation, CellTick), deterministic=True)
        one_cell = Producer(cell, (CellNext,), deterministic=True)
        grid = View(ViewName("grid"), tuple, tuple, on=Generation, fold=_grid_in)
        computed = kind_buffer(CellNext)
        computed_count = kind_count(CellNext)
        is_generation_complete: Predicate[Ctx[CellNext]] = Predicate(
            lambda context: context[computed_count] % cell_count == 0
        )
        compute_cell = Trigger(
            on=CellTick,
            start=one_cell,
            input=lambda context: Neighborhood(
                tick=context.event.tick,
                row=context.event.row,
                col=context.event.col,
                patch=patch_around(context[grid], context.event.row, context.event.col),
            ),
        )
        step = Trigger(
            on=CellNext,
            start=the_world,
            when=is_generation_complete,
            input=lambda context: Generation(
                tick=context.event.tick + 1, grid=_grid_of(context[computed][-cell_count:])
            ),
        )
        super().__init__(
            producers=(the_world, one_cell),
            views=(grid, computed, computed_count),
            triggers=(compute_cell, step),
            initial=(Initial(the_world, Generation(tick=0, grid=first)),),
            termination=any_of(threshold_count(Generation.__name__, generations + 1), quiescence()),
        )
```

**`examples/game_of_life/__init__.py`**, the last three lines, as card 281 creates them. Old:

```python
from .grid import Grid

__all__ = ["Grid"]
```

New:

```python
from .grid import Grid
from .topology import CellNext, CellTick, GameOfLife, Generation

__all__ = ["CellNext", "CellTick", "GameOfLife", "Generation", "Grid"]
```

### Content assertions

- `uv run --locked --extra dev --python 3.12 python -c "from examples.game_of_life import GameOfLife, Generation; from examples.game_of_life.grid import BLINKER; GameOfLife(BLINKER, generations=2).validate()"`
- `sh -c '! grep -nE "\bAny\b|dataclass|KindBuffer|Runtime|when=lambda" examples/game_of_life/topology.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check examples/game_of_life` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check examples/game_of_life` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001 examples/game_of_life/topology.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy examples/game_of_life` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py` returns 0

## observation contract

Card 284 observes the Topology: its grids, its cells and its end.

## rules

- 11: the rule and the edge of the grid stay in `grid.py`; this module holds the events, the bodies and their arrangement.
- 12: `Predicate`, `kind_buffer`, `kind_count`, `threshold_count`, `any_of` and `quiescence` of substrate; `groupby` and `attrgetter` of the standard library.
- 14: a bad grid and a bad number are refused first; each body does one job.
- 15: the class shows its own `__init__`, sets no attribute, and is ready to run once constructed.
- 16: a Producer's input is a frozen Struct. The number of generations is known to the TerminationPolicy alone.
- 18: the class is handed its grid and its number.

## done criteria

`GameOfLife(BLINKER, generations=2)` is a valid Topology, and the package names the class and its events.

## notes

Four things differ from the old module, and none changes what a game computes:

- The input of `world` is the `Generation` it yields, so the body needs no factory and no second Struct.
- `world` no longer asks whether its generation is the last. `threshold_count` ended the run at that event already, so the question was asked twice.
- A generation is complete when the count of `CellNext` is a multiple of the number of cells. The next generation starts only then, so the last cells in the buffer are the ones of this generation. The old Predicate read every `CellNext` so far at each event; `docs/api.md`, "`kind_buffer`", says to use `kind_count` there, and a Predicate over its time budget three times in a row is quarantined.
- The View `grid` holds the newest grid and decodes nothing older. `kind_latest` would give `Generation | None`, and the Trigger would have to rule out a `None` that cannot occur: a `CellTick` always follows its `Generation`.

The rule of `step` is a `Predicate`, because a bare function as a Trigger's `when` is deprecated (`docs/api.md`, "`Predicate`"). Its name is that of the variable. A rule written with `def` would put its name into the Trigger's id, and the id is to stay `world-on-cell-next`, which the old test checked.

`deterministic` was a parameter that nothing in the repository set to false. The Producers are deterministic, and say so.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation is in the next card.
- [x] Two files, one concept.
