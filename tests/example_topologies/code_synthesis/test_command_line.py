# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that the command of code synthesis leaves the artifact and the code in two records."""

from example_topologies.code_synthesis import CodeChunk, OuterArtifact
from example_topologies.code_synthesis.ci_configuration import CODE
from example_topologies.code_synthesis.command_line import main
from example_topologies.recorded_events import recorded


def test_the_command_leaves_two_records_side_by_side(tmp_path):
    assert main(["--root", str(tmp_path / "run")]) == 0

    written = recorded(tmp_path / "run_inner", CodeChunk)
    assert "".join(chunk.text for chunk in written) == CODE
    assert recorded(tmp_path / "run", OuterArtifact) == [OuterArtifact(declarations=2)]


def test_the_inner_record_is_where_the_flag_puts_it(tmp_path, capsys):
    inner = tmp_path / "elsewhere" / "writing"

    main(["--root", str(tmp_path / "run"), "--inner-root", str(inner)])

    told = capsys.readouterr().err
    assert recorded(inner, CodeChunk)
    assert f"2 declarations in {inner}" in told
    assert "1 artifact left the inner run" in told
    assert "inner events in the outer record: none" in told
