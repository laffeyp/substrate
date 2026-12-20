# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that the flags of the two analysts reach their run."""

import pytest

from example_topologies.intel_asymmetry import JointCall
from example_topologies.intel_asymmetry.command_line import main
from example_topologies.recorded_events import recorded


def test_the_analysts_run_for_the_rounds_they_are_given(tmp_path, capsys):
    root = tmp_path / "analysts"

    assert main(["--root", str(root), "--rounds", "2"]) == 0

    assert capsys.readouterr().out == f"{root}\n"
    assert [call.analyst for call in recorded(root, JointCall)] == [1, 2, 1, 2]


def test_analysts_without_a_round_are_a_usage_error(tmp_path, capsys):
    with pytest.raises(SystemExit) as refused:
        main(["--root", str(tmp_path / "analysts"), "--rounds", "0"])

    assert refused.value.code == 2
    assert "at least 1 round" in capsys.readouterr().err
    assert not (tmp_path / "analysts").exists()
