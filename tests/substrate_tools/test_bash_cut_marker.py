# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that bash marks where it cut a long stdout or stderr."""

from __future__ import annotations

import re
from pathlib import Path

from substrate_tools.background_tasks import TaskTable
from substrate_tools.shell_tool import Bash, bash


def _run(root: Path, command: str) -> dict[str, object]:
    return bash(root, "test", TaskTable(root / "bash"), Bash(command))


def test_long_stdout_is_cut_with_a_marker_naming_the_whole(tmp_path: Path) -> None:
    stdout = str(_run(tmp_path, "seq 1 12000")["stdout"])

    marker = re.search(
        r"\[bash: stdout cut to its first 48,000 of ([\d,]+) bytes; the whole output is in (\S+)\.",
        stdout,
    )
    assert marker, stdout[-300:]
    whole = "".join(f"{i}\n" for i in range(1, 12001))
    assert int(marker.group(1).replace(",", "")) == len(whole)
    assert Path(marker.group(2)).read_text() == whole


def test_long_stderr_is_cut_with_a_marker(tmp_path: Path) -> None:
    answer = _run(tmp_path, "seq 1 20000 1>&2")

    assert str(answer["stderr"]).startswith("[bash: stderr cut to its last 48,000 of ")


def test_short_output_has_no_marker(tmp_path: Path) -> None:
    answer = _run(tmp_path, "echo hi; echo err 1>&2")

    assert answer["stdout"] == "hi\n"
    assert answer["stderr"] == "err\n"
