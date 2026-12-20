# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that the flags of the natural conversation reach its run."""

import pytest

from example_topologies.conversation import Turn
from example_topologies.conversation.instruments import Grade
from example_topologies.natural_conversation.command_line import main
from example_topologies.recorded_events import recorded


def test_the_instruments_listen_unless_the_run_is_bare(tmp_path):
    assert main(["--root", str(tmp_path / "with"), "--rounds", "1"]) == 0
    assert main(["--root", str(tmp_path / "bare"), "--rounds", "1", "--bare"]) == 0

    assert len(recorded(tmp_path / "with", Grade)) == 2
    assert recorded(tmp_path / "bare", Grade) == []


def test_the_conversation_runs_for_the_rounds_it_is_given(tmp_path, capsys):
    root = tmp_path / "talk"

    main(["--root", str(root), "--rounds", "2"])

    assert capsys.readouterr().out == f"{root}\n"
    assert len(recorded(root, Turn)) == 4


def test_the_topic_flag_reaches_the_conversation(tmp_path):
    main(["--root", str(tmp_path / "default"), "--rounds", "1"])
    main(["--root", str(tmp_path / "tides"), "--rounds", "1", "--topic", "What moves the tides?"])

    assert recorded(tmp_path / "default", Turn) != recorded(tmp_path / "tides", Turn)


def test_a_conversation_of_no_rounds_is_a_usage_error(tmp_path, capsys):
    with pytest.raises(SystemExit) as refused:
        main(["--root", str(tmp_path / "talk"), "--rounds", "0"])

    assert refused.value.code == 2
    assert "at least 1 round" in capsys.readouterr().err
    assert not (tmp_path / "talk").exists()
