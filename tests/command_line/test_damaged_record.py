# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""A command that reads a record damaged inside its open segment ends with one line of error and a
nonzero exit, not a traceback, and the file keeps its bytes."""

from pathlib import Path

import pytest
from click.testing import CliRunner

from substrate.cli import main
from substrate.runtime.execution import Runtime
from tests.support.pause_resume import pause_resume_topology


async def _damaged(root: Path) -> bytes:
    await Runtime(root, persistent=True).run(pause_resume_topology)
    hot = next(root.glob("events-*.open.jsonl"))
    lines = hot.read_bytes().split(b"\n")
    line = bytearray(lines[2])
    line[len(line) // 2] ^= 1
    lines[2] = bytes(line)
    hot.write_bytes(b"\n".join(lines))
    return hot.read_bytes()


@pytest.mark.parametrize("command", [["tail"], ["narrate"], ["inspect", "--seq", "1"]])
async def test_a_reading_command_reports_damage_in_one_line(
    tmp_path: Path, command: list[str]
) -> None:
    root = tmp_path / "rec"
    before = await _damaged(root)
    result = CliRunner().invoke(main, [command[0], str(root), *command[1:]])
    assert result.exit_code == 1
    assert "Error: damage in events-000001.open.jsonl at line 2" in result.output
    assert "expected seq 2" in result.output
    assert "Traceback" not in result.output
    assert next(root.glob("events-*.open.jsonl")).read_bytes() == before
