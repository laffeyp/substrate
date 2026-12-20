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
