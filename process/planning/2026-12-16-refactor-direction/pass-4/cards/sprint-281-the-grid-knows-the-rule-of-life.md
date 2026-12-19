---
id: 281
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 281 — the grid of the Game of Life and its rule are one module

## scope

The package `examples/game_of_life/` is created with `grid.py`, which holds the grid, the patch of nine cells around a cell, the rule that decides a cell's next state, and the two patterns a game starts from. The package's face names the type `Grid`.

## prerequisites

- 006 (creates `examples/`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "The examples"
- `src/substrate/examples/game_of_life.py`, `blinker`, `glider`, `_patch` and `_life`

## signal contract

### Emits

- none; the module runs nothing

### Consumes

- the files under `context_files`

### Invariants

- The two patterns are the grids that `blinker()` and `glider()` return today.
- A cell outside the grid is dead, as today.
- The old module does not change.

## artifact contract

### Files created

- `examples/game_of_life/__init__.py`
- `examples/game_of_life/grid.py`

### Files modified

- none

### Edits

**`examples/game_of_life/__init__.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Conway's Game of Life as a Topology."""

from .grid import Grid

__all__ = ["Grid"]
```

**`examples/game_of_life/grid.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The grid of the Game of Life, the rule for one cell, and two patterns to start from."""

from __future__ import annotations

type Grid = tuple[tuple[int, ...], ...]

BLINKER: Grid = (
    (0, 0, 0, 0, 0),
    (0, 0, 1, 0, 0),
    (0, 0, 1, 0, 0),
    (0, 0, 1, 0, 0),
    (0, 0, 0, 0, 0),
)

GLIDER: Grid = (
    (0, 0, 0, 0, 0, 0, 0),
    (0, 0, 1, 0, 0, 0, 0),
    (0, 0, 0, 1, 0, 0, 0),
    (0, 1, 1, 1, 0, 0, 0),
    (0, 0, 0, 0, 0, 0, 0),
    (0, 0, 0, 0, 0, 0, 0),
    (0, 0, 0, 0, 0, 0, 0),
)


def is_rectangular(grid: Grid) -> bool:
    widths = {len(row) for row in grid}
    return len(widths) == 1 and 0 not in widths


def patch_around(grid: Grid, row: int, col: int) -> Grid:
    return tuple(
        tuple(_state_at(grid, r, c) for c in range(col - 1, col + 2))
        for r in range(row - 1, row + 2)
    )


def next_state(patch: Grid) -> int:
    alive = patch[1][1]
    neighbors = sum(map(sum, patch)) - alive
    return int(neighbors == 3 or (alive == 1 and neighbors == 2))


def _state_at(grid: Grid, row: int, col: int) -> int:
    is_inside = 0 <= row < len(grid) and 0 <= col < len(grid[0])
    return grid[row][col] if is_inside else 0
```

### Content assertions

- `uv run --locked --extra dev --python 3.12 python -c "from examples.game_of_life.grid import BLINKER, GLIDER; from substrate.examples.game_of_life import blinker, glider; assert [list(row) for row in BLINKER] == blinker(); assert [list(row) for row in GLIDER] == glider()"`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check examples/game_of_life` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check examples/game_of_life` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001 examples/game_of_life/grid.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy examples/game_of_life` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py` returns 0

## observation contract

Card 282 observes the module: the next state of a cell and the patch at a corner.

## rules

- 11: the rule of Life is known to this module alone; the Topology knows how a generation is computed by many Producers.
- 12: `sum` and `map`; the rule and the edge are those of the old module.
- 16: a grid is a frozen tuple of rows with a name of its own.
- 18: every function takes values and returns values.

## done criteria

`examples.game_of_life.grid` holds the rule and the two patterns, and the patterns equal the old ones.

## notes

The form lets a `topology.py` that holds more than one decision be cut into modules the deck names. `DECK-no-model.md` names this one.

`blinker()` and `glider()` took the size of the grid, and no caller in the repository gave one, so the patterns are constants.

The rule is B3/S23: a dead cell with three live neighbors is born, and a live cell with two or three lives on.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation is in the next card.
- [x] Two files, one concept.
