# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the recorded arguments, results and file trees of edit_file and write_file."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest

from substrate.testing_support.tool_argument_tables import pair, table_rows
from substrate.testing_support.tool_arguments import at_root, mask_root, observe
from tests.support.tool_argument_suite import TABLE_FOLDER, file_and_shell_tools


@pytest.fixture
def workspace(tmp_path: Path) -> Path:
    workspace = tmp_path / "ws"
    (workspace / "dir").mkdir(parents=True)
    (workspace / "code.py").write_text("old = 1\nold = old + old\n", encoding="utf-8")
    (workspace / "uniq.py").write_text("alpha\nbeta\n", encoding="utf-8")
    return workspace


def _files_of(folder: Path) -> dict[str, str]:
    return {
        str(path.relative_to(folder)): path.read_text(encoding="utf-8")
        for path in sorted(folder.rglob("*"))
        if path.is_file()
    }


def _with_the_files_after_it(
    workspace: Path, run: Callable[..., object]
) -> Callable[[object], list[object]]:
    return lambda args: [run(args, None), _files_of(workspace)]


def _observed(workspace: Path, name: str, named: dict[str, Any]) -> object:
    run = file_and_shell_tools(workspace)[name].run
    suite = file_and_shell_tools(workspace, wrap={name: _with_the_files_after_it(workspace, run)})
    return mask_root(observe(suite, name, at_root(named, workspace)), workspace)


_EDIT_FILE_CASES = table_rows(TABLE_FOLDER, "rest_of_suite", "edit_file_cases", result=pair)


@pytest.mark.parametrize(
    ("label", "named", "args", "result"),
    _EDIT_FILE_CASES,
    ids=[case[0] for case in _EDIT_FILE_CASES],
)
def test_an_edit_leaves_the_recorded_files(
    workspace: Path, label: str, named: dict[str, Any], args: list[Any], result: object
) -> None:
    assert _observed(workspace, "edit_file", named) == (args, result)


_WRITE_FILE_CASES = table_rows(TABLE_FOLDER, "rest_of_suite", "write_file_cases", result=pair)


@pytest.mark.parametrize(
    ("label", "named", "args", "result"),
    _WRITE_FILE_CASES,
    ids=[case[0] for case in _WRITE_FILE_CASES],
)
def test_a_write_leaves_the_recorded_files(
    workspace: Path, label: str, named: dict[str, Any], args: list[Any], result: object
) -> None:
    assert _observed(workspace, "write_file", named) == (args, result)
