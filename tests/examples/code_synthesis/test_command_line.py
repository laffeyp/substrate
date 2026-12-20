# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that the command of code synthesis leaves the artifact and the code in two records."""

from examples.code_synthesis import CodeChunk, OuterArtifact
from examples.code_synthesis.ci_configuration import CODE
from examples.code_synthesis.command_line import main
from tests.support.recorded_events import recorded


def test_the_command_leaves_two_records_side_by_side(tmp_path):
    assert main(["--root", str(tmp_path / "run")]) == 0

    written = recorded(tmp_path / "run_inner", CodeChunk)
    assert "".join(chunk.text for chunk in written) == CODE
    assert recorded(tmp_path / "run", OuterArtifact) == [OuterArtifact(declarations=2)]
