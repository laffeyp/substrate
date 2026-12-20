# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that a command that reads a damaged record prints one error line and keeps its bytes."""

from pathlib import Path

import pytest
from click.testing import CliRunner

from substrate.record.record_reader import hot_segment
from substrate_command_line import main
from tests.support.pause_resume import pause_resume_topology


@pytest.fixture
async def damaged(tmp_path: Path) -> Path:
    await pause_resume_topology.run(tmp_path, persistent=True)
    segment = hot_segment(tmp_path)
    assert segment is not None
    lines = segment.read_bytes().split(b"\n")
    third = bytearray(lines[2])
    third[len(third) // 2] ^= 1
    segment.write_bytes(b"\n".join([*lines[:2], bytes(third), *lines[3:]]))
    return segment


@pytest.mark.parametrize("command", [["tail"], ["narrate"], ["inspect", "--seq", "1"]])
def test_a_reading_command_reports_damage_in_one_line(damaged: Path, command: list[str]) -> None:
    before = damaged.read_bytes()

    result = CliRunner().invoke(main, [command[0], str(damaged.parent), *command[1:]])

    assert result.exit_code == 1
    assert "Error: damage in events-000001.open.jsonl at line 2" in result.output
    assert "expected seq 2" in result.output
    assert "Traceback" not in result.output
    assert damaged.read_bytes() == before
