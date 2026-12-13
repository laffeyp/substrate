# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""K295: `bash` says when it cut its output.

Before: stdout came back as its first 8,000 bytes and stderr as its last 2,000 characters, with
nothing to say either was cut. A model read 222 lines of a 4,000-line file and answered 222. The
caps now sit at 48,000 bytes / 48,000 characters (sprint 433).
"""

from __future__ import annotations

import re
from pathlib import Path

from substrate.agents.tools.shell_tool import Bash
from substrate.agents.tools.background_tasks import TaskTable
from substrate.home import substrate_home
from substrate.agents.tools.suite import file_and_shell_suite
from tests.support.shell_exclusions import SHELL_EXCLUSIONS


def _bash(root: Path, command: str) -> dict[str, object]:
    out = file_and_shell_suite(
        root,
        owner="t295",
        tasks=TaskTable(substrate_home() / "bash"),
        environment_exclusions=SHELL_EXCLUSIONS,
    )["bash"].run(Bash(command))
    assert isinstance(out, dict)
    return out


def test_long_stdout_is_cut_with_a_marker_naming_the_whole(tmp_path: Path) -> None:
    out = _bash(tmp_path, "seq 1 12000")
    stdout = str(out["stdout"])
    m = re.search(
        r"\[bash: stdout cut to its first 48,000 of ([\d,]+) bytes; the whole output is in (\S+)\.",
        stdout,
    )
    assert m, stdout[-300:]
    total = int(m.group(1).replace(",", ""))
    assert total == len("".join(f"{i}\n" for i in range(1, 12001)))
    assert Path(m.group(2)).read_text().splitlines()[-1] == "12000"


def test_long_stderr_is_cut_with_a_marker(tmp_path: Path) -> None:
    out = _bash(tmp_path, "seq 1 20000 1>&2")
    assert str(out["stderr"]).startswith("[bash: stderr cut to its last 48,000 of ")


def test_short_output_has_no_marker(tmp_path: Path) -> None:
    out = _bash(tmp_path, "echo hi; echo err 1>&2")
    assert out["stdout"] == "hi\n" and "[bash:" not in str(out["stderr"])
