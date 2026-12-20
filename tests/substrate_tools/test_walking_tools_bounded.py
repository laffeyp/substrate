# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that glob and grep stop at their hit caps and that a cancel stops the file walk."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

import pytest

from substrate.testing_support.tool_arguments import cancel_ctx
from substrate_tools.exceptions import ToolCancelledError
from substrate_tools.file_tools import (
    MAX_GLOB_HITS,
    MAX_GREP_HITS,
    Glob,
    Grep,
    glob,
    grep,
    walk_files,
)


def _write_files(root: Path, count: int, text: str) -> None:
    for i in range(count):
        folder = root / f"d{i // 40:02}"
        folder.mkdir(exist_ok=True)
        (folder / f"f{i:04}.txt").write_text(text)


def test_a_glob_over_more_files_than_the_cap_stops_at_the_cap(tmp_path: Path) -> None:
    _write_files(tmp_path, MAX_GLOB_HITS * 2, "x")

    *hits, marker = glob(tmp_path, Glob("**/*"))

    assert len(hits) == MAX_GLOB_HITS
    assert all(Path(hit).is_relative_to(tmp_path) for hit in hits)
    assert marker == f"… (more than {MAX_GLOB_HITS} files; narrow the pattern or root)"


def test_a_glob_of_exactly_the_cap_has_no_marker(tmp_path: Path) -> None:
    _write_files(tmp_path, MAX_GLOB_HITS, "x")

    hits = glob(tmp_path, Glob("**/*"))

    assert len(hits) == MAX_GLOB_HITS
    assert not hits[-1].startswith("…")


def test_a_grep_stops_at_the_cap(tmp_path: Path) -> None:
    _write_files(tmp_path, 30, "needle\n" * 10)

    *hits, marker = grep(tmp_path, Grep("needle"))

    assert len(hits) == MAX_GREP_HITS
    assert marker == f"… (capped at {MAX_GREP_HITS} matches; narrow the pattern or path)"


def test_a_cancel_stops_the_walk_between_directories(tmp_path: Path) -> None:
    (tmp_path / "first.txt").write_text("x")
    _write_files(tmp_path, 80, "x")
    hooks: list[Callable[[], None]] = []
    walk = walk_files(tmp_path, cancel_ctx(hooks))
    assert next(walk).name == "first.txt"

    (stop,) = hooks
    stop()

    with pytest.raises(ToolCancelledError):
        next(walk)
