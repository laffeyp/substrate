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
