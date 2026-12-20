# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that the command of the Game of Life runs the game its flags name."""

import pytest

from examples.game_of_life import Generation
from examples.game_of_life.command_line import main
from examples.game_of_life.grid import BLINKER, GLIDER
from tests.support.recorded_events import recorded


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
