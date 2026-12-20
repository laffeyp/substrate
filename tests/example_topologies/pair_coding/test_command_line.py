# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that the command of pair coding writes the file and the chunks it is given."""

import pytest

from example_topologies.pair_coding import CodeChunk
from example_topologies.pair_coding.command_line import main
from example_topologies.recorded_events import recorded


def test_the_command_writes_the_chunks_of_the_file_it_is_given(tmp_path):
    exit_code = main(["--root", str(tmp_path), "--chunks", "2", "--file", "sum.py"])

    chunks = [(chunk.file_path, chunk.chunk_index) for chunk in recorded(tmp_path, CodeChunk)]
    assert exit_code == 0
    assert chunks == [("sum.py", 0), ("sum.py", 1)]


def test_no_chunks_is_a_usage_error(tmp_path, capsys):
    with pytest.raises(SystemExit):
        main(["--root", str(tmp_path), "--chunks", "0"])

    assert "chunks must be >= 1, got 0" in capsys.readouterr().err
