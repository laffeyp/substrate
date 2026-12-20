# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The grid of the Game of Life, the rule for one cell, and two patterns of any size."""

from __future__ import annotations

from collections.abc import Collection

type Grid = tuple[tuple[int, ...], ...]


def blinker(rows: int = 5, cols: int = 5) -> Grid:
    row, col = rows // 2, cols // 2
    return _grid_with(((row - 1, col), (row, col), (row + 1, col)), rows, cols)


def glider(rows: int = 7, cols: int = 7) -> Grid:
    return _grid_with(((1, 2), (2, 3), (3, 1), (3, 2), (3, 3)), rows, cols)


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


def _grid_with(alive: Collection[tuple[int, int]], rows: int, cols: int) -> Grid:
    if not all(0 <= row < rows and 0 <= col < cols for row, col in alive):
        raise ValueError(f"the pattern does not fit in {rows} rows and {cols} columns")
    return tuple(tuple(int((row, col) in alive) for col in range(cols)) for row in range(rows))


BLINKER = blinker()
GLIDER = glider()
