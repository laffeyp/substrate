# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that the command of recursive decomposition runs with the numbers it is given."""

import pytest

from example_topologies.recursive_decomposition import DepthBudgetExceeded, SolutionReached
from example_topologies.recursive_decomposition.command_line import main
from example_topologies.recorded_events import recorded


def test_the_command_cuts_the_task_to_the_depth_and_fanout_it_is_given(tmp_path):
    exit_code = main(["--root", str(tmp_path), "--depth", "2", "--fanout", "3"])

    assert exit_code == 0
    assert len(recorded(tmp_path, SolutionReached)) == 9


@pytest.mark.parametrize(("budget", "stopped"), [("0", 2), ("1", 4)])
def test_the_command_stops_at_the_depth_budget_it_is_given(tmp_path, budget, stopped):
    exit_code = main(["--root", str(tmp_path), "--depth", "5", "--depth-budget", budget])

    assert exit_code == 0
    assert recorded(tmp_path, SolutionReached) == []
    assert len(recorded(tmp_path, DepthBudgetExceeded)) == stopped


@pytest.mark.parametrize(
    ("flag", "number", "message"),
    [
        ("--depth", "0", "depth must be >= 1, got 0"),
        ("--fanout", "0", "fanout must be >= 1, got 0"),
        ("--depth-budget", "-1", "depth_budget must be >= 0, got -1"),
    ],
)
def test_a_number_the_example_cannot_keep_to_is_a_usage_error(
    tmp_path, capsys, flag, number, message
):
    with pytest.raises(SystemExit):
        main(["--root", str(tmp_path), flag, number])

    assert message in capsys.readouterr().err
