# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that the command of k-means clusters the points of the file it is given."""

import pytest

from example_topologies.k_means import Assigned, CentersMoved, Settled
from example_topologies.k_means.ci_configuration import POINTS
from example_topologies.k_means.command_line import main
from example_topologies.recorded_events import recorded


@pytest.fixture
def points_file(tmp_path):
    path = tmp_path / "points.csv"
    path.write_text("0,0\n0,1\n\n10,0\n10,1\n")
    return path


def test_the_points_of_the_file_are_clustered(tmp_path, points_file):
    root = tmp_path / "record"

    exit_code = main(["--points", str(points_file), "--clusters", "2", "--root", str(root)])

    assert exit_code == 0
    assert recorded(root, Assigned)[0].clusters == (0, 1, 0, 1)
    assert [len(settled.centers) for settled in recorded(root, Settled)] == [2]


def test_the_rounds_are_no_more_than_the_flag_allows(tmp_path):
    main(["--rounds", "2", "--root", str(tmp_path)])

    assert [moved.round for moved in recorded(tmp_path, CentersMoved)] == [1, 2]


def test_without_a_file_the_examples_own_points_are_clustered(tmp_path):
    main(["--root", str(tmp_path)])

    assert len(recorded(tmp_path, Assigned)[0].clusters) == len(POINTS)


@pytest.mark.parametrize(
    ("text", "message"),
    [
        ("x,y\n1,2\n", "could not convert string to float: 'x'"),
        ("1,2\n", "1 different points cannot make 3 clusters"),
        ("1" * 140_000, "field larger than field limit"),
    ],
    ids=["a-heading", "too-few-points", "too-long-a-field"],
)
def test_a_file_that_cannot_be_clustered_is_a_usage_error(tmp_path, capsys, text, message):
    path = tmp_path / "points.csv"
    path.write_text(text)

    with pytest.raises(SystemExit):
        main(["--points", str(path), "--root", str(tmp_path / "record")])

    assert message in capsys.readouterr().err


def test_a_file_that_is_not_there_is_a_usage_error(tmp_path, capsys):
    with pytest.raises(SystemExit):
        main(["--points", str(tmp_path / "missing.csv"), "--root", str(tmp_path / "record")])

    assert "missing.csv" in capsys.readouterr().err
