# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that the command of the pipeline pauses, resumes, and refuses to resume nothing."""

import pytest

from example_topologies.pipeline import Recovered, Row
from example_topologies.pipeline.command_line import main
from substrate import read_record
from example_topologies.recorded_events import recorded


def test_the_command_pauses_and_a_second_one_recovers_the_row(tmp_path):
    root = ["--root", str(tmp_path / "run")]

    assert main(root) == 2
    assert main([*root, "--override", "2"]) == 0

    assert recorded(tmp_path / "run", Recovered) == [Recovered(row=2, by="operator")]


def test_the_rows_are_those_the_flag_names(tmp_path):
    main(["--rows", "one", "--root", str(tmp_path)])

    assert recorded(tmp_path, Row) == [Row(row=0, raw="one")]


@pytest.mark.parametrize(
    ("earlier", "row"),
    [
        ([], "2"),
        ([["--rows", "one"]], "0"),
        ([[], ["--override", "2"]], "2"),
        ([[]], "0"),
    ],
    ids=["an empty folder", "a run without a fault", "a resumed run", "a sound row"],
)
def test_an_override_that_no_run_waits_for_is_a_usage_error(tmp_path, capsys, earlier, row):
    root = ["--root", str(tmp_path)]
    for arguments in earlier:
        main([*arguments, *root])
    before = list(read_record(tmp_path))

    with pytest.raises(SystemExit):
        main(["--override", row, *root])

    assert f"holds no run that paused for row {row}" in capsys.readouterr().err
    assert list(read_record(tmp_path)) == before


def test_the_command_tells_the_fate_of_each_row_and_the_recovery(tmp_path, capsys):
    root = ["--root", str(tmp_path)]
    main(root)
    paused = capsys.readouterr().err
    main([*root, "--override", "2"])
    resumed = capsys.readouterr().err

    assert "row 0 became" in paused
    assert "an answer was refused (unknown_kind): {'junk': '<<invalid>>', 'row': 1}" in paused
    assert "malformed row 3" in paused
    assert "row 2 was given up after 2 attempts" in paused
    assert "pause-await-input, resumed by OperatorOverride" in paused
    assert "recovered" not in paused
    assert "row 2 was recovered by the operator" in resumed
    assert "events of 1 run, numbered without a gap: True" in resumed
