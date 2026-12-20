# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the generations a Game of Life records, the parts it is made of, and what it refuses."""

from collections import Counter

import pytest

from example_topologies.game_of_life import CellNext, GameOfLife, Generation
from example_topologies.game_of_life.grid import BLINKER, GLIDER
from substrate import RUN_FINALISED, RunStatus, first_divergence, read_last_envelope
from substrate_testing.time_budget import NO_BUDGET_US
from example_topologies.recorded_events import recorded

BLINKER_TURNED = (
    (0, 0, 0, 0, 0),
    (0, 0, 0, 0, 0),
    (0, 1, 1, 1, 0),
    (0, 0, 0, 0, 0),
    (0, 0, 0, 0, 0),
)


async def test_the_blinker_turns_and_turns_back(tmp_path):
    result = await GameOfLife(BLINKER, generations=2).run(tmp_path)

    assert result.status is RunStatus.FINALISED
    assert recorded(tmp_path, Generation) == [
        Generation(tick=0, grid=BLINKER),
        Generation(tick=1, grid=BLINKER_TURNED),
        Generation(tick=2, grid=BLINKER),
    ]


async def test_the_glider_moves_one_cell_down_and_right_in_four_generations(tmp_path):
    await GameOfLife(GLIDER, generations=4).run(tmp_path)

    moved = ((0,) * 7, *((0, *row[:-1]) for row in GLIDER[:-1]))
    assert recorded(tmp_path, Generation)[-1] == Generation(tick=4, grid=moved)


async def test_each_cell_is_computed_once_for_each_new_generation(tmp_path):
    await GameOfLife(BLINKER, generations=2).run(tmp_path)

    computed = recorded(tmp_path, CellNext)
    assert Counter(cell.tick for cell in computed) == {0: 25, 1: 25}
    assert len({(cell.tick, cell.row, cell.col) for cell in computed}) == 50


async def test_the_run_is_finalised_at_the_last_generation(tmp_path):
    await GameOfLife(BLINKER, generations=0).run(tmp_path)

    assert recorded(tmp_path, Generation) == [Generation(tick=0, grid=BLINKER)]
    assert read_last_envelope(tmp_path)["kind"] == RUN_FINALISED


async def test_two_games_from_one_grid_have_one_record(tmp_path):
    for name in ("first", "second"):
        await GameOfLife(BLINKER, generations=2).run(tmp_path / name, budget_us=NO_BUDGET_US)

    assert first_divergence(tmp_path / "first", tmp_path / "second") is None


def test_a_world_and_a_cell_start_each_other():
    game = GameOfLife(BLINKER, generations=2)

    assert {producer.kind for producer in game.producers} == {"world", "cell"}
    assert {trigger.id for trigger in game.triggers} == {"cell-on-cell-tick", "world-on-cell-next"}


def test_a_grid_that_is_not_rectangular_is_refused():
    with pytest.raises(ValueError, match="must be rectangular"):
        GameOfLife(((0, 1), (1,)), generations=2)


def test_a_negative_number_of_generations_is_refused():
    with pytest.raises(ValueError, match="cannot be negative: -1"):
        GameOfLife(BLINKER, generations=-1)


async def test_a_game_without_arguments_is_the_blinker_for_two_generations(tmp_path):
    await GameOfLife().run(tmp_path)

    assert [generation.grid for generation in recorded(tmp_path, Generation)] == [
        BLINKER,
        BLINKER_TURNED,
        BLINKER,
    ]
