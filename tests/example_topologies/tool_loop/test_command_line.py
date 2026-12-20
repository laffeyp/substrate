# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that the command of the tool loop makes no more tool calls than it is given steps."""

import pytest

from example_topologies.tool_loop.command_line import main
from example_topologies.tool_loop import ToolCall
from example_topologies.recorded_events import recorded


@pytest.mark.parametrize(("max_steps", "tools"), [(1, ["add"]), (4, ["add", "mul"])])
def test_the_command_calls_tools_for_the_steps_it_is_given(tmp_path, max_steps, tools):
    exit_code = main(["--root", str(tmp_path), "--max-steps", str(max_steps)])

    assert exit_code == 0
    assert [call.tool for call in recorded(tmp_path, ToolCall)] == tools


def test_no_steps_is_a_usage_error(tmp_path, capsys):
    with pytest.raises(SystemExit):
        main(["--root", str(tmp_path), "--max-steps", "0"])

    assert "max_steps must be >= 1, got 0" in capsys.readouterr().err
