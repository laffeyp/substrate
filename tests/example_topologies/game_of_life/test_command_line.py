# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that the command of the Game of Life runs the game its flags name."""

import pytest

from example_topologies.game_of_life import Generation
from example_topologies.game_of_life.command_line import main
from example_topologies.game_of_life.grid import BLINKER, GLIDER
from example_topologies.recorded_events import recorded


def test_the_flags_name_the_pattern_and_the_generations(tmp_path):
    exit_code = main(["--pattern", "glider", "--generations", "1", "--root", str(tmp_path)])

    first, second = recorded(tmp_path, Generation)
    assert exit_code == 0
    assert (first.grid, second.tick) == (GLIDER, 1)


def test_without_flags_the_blinker_turns_and_turns_back(tmp_path):
    main(["--root", str(tmp_path)])

    first, _, last = recorded(tmp_path, Generation)
    assert first.grid == last.grid == BLINKER


def test_a_negative_number_of_generations_is_a_usage_error(tmp_path, capsys):
    with pytest.raises(SystemExit):
        main(["--generations", "-1", "--root", str(tmp_path)])

    assert "cannot be negative: -1" in capsys.readouterr().err


def test_the_size_flag_gives_the_rows_and_the_columns(tmp_path):
    main(["--size", "4", "9", "--generations", "0", "--root", str(tmp_path)])

    (only,) = recorded(tmp_path, Generation)
    assert (len(only.grid), len(only.grid[0])) == (4, 9)


def test_a_size_too_small_for_the_pattern_is_a_usage_error(tmp_path, capsys):
    with pytest.raises(SystemExit):
        main(["--pattern", "glider", "--size", "3", "3", "--root", str(tmp_path)])

    assert "does not fit in 3 rows and 3 columns" in capsys.readouterr().err
