# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that the flags of the debate reach its run."""

import pytest

from example_topologies.conversation import Turn
from example_topologies.debate.command_line import main
from example_topologies.recorded_events import recorded


def test_the_debate_runs_for_the_rounds_it_is_given(tmp_path, capsys):
    root = tmp_path / "debate"

    assert main(["--root", str(root), "--rounds", "2"]) == 0

    assert capsys.readouterr().out == f"{root}\n"
    assert len(recorded(root, Turn)) == 4


def test_the_topic_flag_reaches_the_debate(tmp_path):
    main(["--root", str(tmp_path / "default"), "--rounds", "1"])
    main(["--root", str(tmp_path / "tea"), "--rounds", "1", "--topic", "Tea is best."])

    assert recorded(tmp_path / "default", Turn) != recorded(tmp_path / "tea", Turn)


def test_a_debate_of_no_rounds_is_a_usage_error(tmp_path, capsys):
    with pytest.raises(SystemExit) as refused:
        main(["--root", str(tmp_path / "debate"), "--rounds", "0"])

    assert refused.value.code == 2
    assert "at least 1 round" in capsys.readouterr().err
    assert not (tmp_path / "debate").exists()
