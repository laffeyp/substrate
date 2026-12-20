# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that the flags of the prisoner's dilemma reach its run."""

import pytest

from example_topologies.prisoners_dilemma import Decision
from example_topologies.prisoners_dilemma.command_line import main
from example_topologies.recorded_events import recorded


def test_the_dilemma_runs_into_the_folder_it_is_given(tmp_path, capsys):
    root = tmp_path / "dilemma"

    assert main(["--root", str(root)]) == 0

    assert capsys.readouterr().out == f"{root}\n"
    assert [decision.prisoner for decision in recorded(root, Decision)] == [1, 2]


def test_the_prisoners_may_be_given_more_rounds(tmp_path):
    main(["--root", str(tmp_path), "--rounds", "2"])

    assert [decision.prisoner for decision in recorded(tmp_path, Decision)] == [1, 2, 1, 2]


def test_a_dilemma_of_no_rounds_is_a_usage_error(tmp_path, capsys):
    with pytest.raises(SystemExit) as refused:
        main(["--root", str(tmp_path / "dilemma"), "--rounds", "0"])

    assert refused.value.code == 2
    assert "at least 1 round" in capsys.readouterr().err
    assert not (tmp_path / "dilemma").exists()
