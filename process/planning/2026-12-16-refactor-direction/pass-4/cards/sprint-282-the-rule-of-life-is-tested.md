---
id: 282
status: pending
phase: 4
pass_kind: observation
---

# Sprint 282 — the rule of Life is tested

## scope

`tests/examples/game_of_life/test_grid.py` is created. It checks the next state of a cell for each number of neighbors that matters, the patch at a corner of the grid, and which grids are rectangular.

## prerequisites

- 281 (creates `examples/game_of_life/grid.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `examples/game_of_life/grid.py`, as card 281 creates it

## signal contract

### Emits

- none; no Topology runs

### Consumes

- the files under `context_files`

### Invariants

- The test calls only the public functions of the module.

## artifact contract

### Files created

- `tests/examples/game_of_life/test_grid.py`

### Files modified

- none

### Edits

**`tests/examples/game_of_life/test_grid.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the rule of the Game of Life for one cell, and the patch of cells it is given."""

import pytest

from examples.game_of_life.grid import is_rectangular, next_state, patch_around


@pytest.mark.parametrize(
    ("patch", "state"),
    [
        (((1, 0, 0), (0, 1, 0), (0, 0, 0)), 0),
        (((1, 1, 0), (0, 1, 0), (0, 0, 0)), 1),
        (((1, 1, 1), (0, 1, 0), (0, 0, 0)), 1),
        (((1, 1, 1), (1, 1, 0), (0, 0, 0)), 0),
        (((1, 1, 0), (0, 0, 0), (0, 0, 0)), 0),
        (((1, 1, 1), (0, 0, 0), (0, 0, 0)), 1),
    ],
    ids=["lonely", "two-neighbors", "three-neighbors", "crowded", "stays-dead", "born"],
)
def test_the_neighbors_decide_the_next_state_of_a_cell(patch, state):
    assert next_state(patch) == state


def test_the_cells_beyond_the_edge_are_dead():
    grid = ((1, 2), (3, 4))

    assert patch_around(grid, 0, 0) == ((0, 0, 0), (0, 1, 2), (0, 3, 4))
    assert patch_around(grid, 1, 1) == ((1, 2, 0), (3, 4, 0), (0, 0, 0))


@pytest.mark.parametrize(
    ("grid", "expected"),
    [(((0, 1), (1, 0)), True), (((0, 1), (1,)), False), (((),), False), ((), False)],
    ids=["rectangle", "ragged", "no-columns", "no-rows"],
)
def test_a_grid_is_rectangular_when_its_rows_are_equally_long(grid, expected):
    assert is_rectangular(grid) is expected
```

### Content assertions

- `sh -c 'test "$(grep -c "^def test_" tests/examples/game_of_life/test_grid.py)" -eq 3'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/examples/game_of_life/test_grid.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/examples/game_of_life/test_grid.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/game_of_life/test_grid.py` returns 0

## observation contract

### Input fixtures

- Six patches of nine cells, a grid of four cells, and four grids for the check of shape.

### Expected output

- The states, patches and answers the tests name.

## rules

- 10: the test is named for the module it tests.
- 21: each test checks one behavior by what a caller gets back.

## done criteria

The three tests, eleven cases in all, pass.

## notes

The numbers 1 to 4 in the grid of the edge test are there so that each cell can be told from the others. `patch_around` copies cells and does not judge them.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One file, one concept.
