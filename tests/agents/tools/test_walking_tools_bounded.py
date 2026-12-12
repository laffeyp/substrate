# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""UI sprint 107: glob and grep stop at their caps and at the user's interrupt.

A model in the Axis B shakeout called `glob("**/*", "/")`. The tool sorted every match on the
disk before applying its 200-hit cap (grep sorted `rglob("*")` the same way), and the walk ran in
a worker thread that the interrupt could not reach, so the turn ran past the flow's 300 s limit.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from substrate.agents.tools import file_tools
from substrate.agents.tools.file_tools import MAX_GLOB_HITS, MAX_GREP_HITS, Glob, Grep, glob, grep
from substrate.agents.tools.tool import ToolCancelled
from substrate.agents.testing.tool_arguments import cancel_ctx


def test_glob_over_a_tree_larger_than_the_cap_stops_at_the_cap(tmp_path: Path) -> None:
    for d in range(10):
        (tmp_path / f"d{d:02}").mkdir()
        for i in range(MAX_GLOB_HITS // 5):
            (tmp_path / f"d{d:02}" / f"f{i:02}.txt").write_text("x")
    assert sum(1 for f in tmp_path.rglob("*") if f.is_file()) > MAX_GLOB_HITS
    hits = glob(tmp_path, Glob("**/*", str(tmp_path)))
    assert len(hits) == MAX_GLOB_HITS + 1
    assert all(h.startswith(str(tmp_path)) for h in hits[:-1])
    assert hits[-1].startswith("… (more than")


def test_grep_stops_at_the_cap(tmp_path: Path) -> None:
    for i in range(30):
        (tmp_path / f"f{i:02}.txt").write_text("needle\n" * 10)
    hits = grep(tmp_path, Grep("needle"))
    assert len(hits) == MAX_GREP_HITS + 1
    assert hits[-1].startswith("… (capped at")


def test_a_cancel_stops_the_walk_between_directories(tmp_path: Path) -> None:
    """run_tool runs the hooks a tool registered when its call is cancelled; the walk's hook sets
    an event it checks at every directory."""
    (tmp_path / "first.txt").write_text("x")
    for i in range(50):
        (tmp_path / f"d{i:02}").mkdir()
        (tmp_path / f"d{i:02}" / "f.txt").write_text("x")
    hooks: list = []
    walk = file_tools.walk_files(tmp_path, cancel_ctx(hooks))
    assert next(walk).name == "first.txt"
    assert len(hooks) == 1, "the walk registered its stop with run_tool"
    hooks[0]()  # what run_tool does when the user interrupts
    with pytest.raises(ToolCancelled):
        next(walk)
