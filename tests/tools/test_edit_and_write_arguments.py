# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the recorded arguments, results and file trees of edit_file and write_file."""

from __future__ import annotations

import shutil
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest
from substrate.testing_support.tool_arguments import at_root, mask_root
from substrate.testing_support.tool_arguments import observe

from tests.support.tool_argument_suite import file_and_shell_tools
from substrate.testing_support.tool_argument_tables import pair, table_rows


def _snapshot(ws: Path) -> dict[str, str]:
    return {
        str(p.relative_to(ws)): p.read_text(encoding="utf-8")
        for p in sorted(ws.rglob("*"))
        if p.is_file()
    }


def _fixture_ws(ws: Path) -> None:
    if ws.exists():
        shutil.rmtree(ws)
    ws.mkdir()
    (ws / "code.py").write_text("old = 1\nold = old + old\n", encoding="utf-8")
    (ws / "uniq.py").write_text("alpha\nbeta\n", encoding="utf-8")
    (ws / "dir").mkdir()


def _stateful(ws: Path, call: Callable[[Any], Any]) -> Callable[[Any], Any]:

    def run(a: Any) -> Any:
        _fixture_ws(ws)
        result = call(a)
        return [result, _snapshot(ws)]

    return run


TABLE_FOLDER = Path(__file__).resolve().parents[1] / "fixtures" / "tool_args"
_EDIT_FILE_CASES = table_rows(TABLE_FOLDER, "rest_of_suite", "edit_file_cases", result=pair)


@pytest.mark.parametrize(
    ("label", "named", "args", "result"), _EDIT_FILE_CASES, ids=[c[0] for c in _EDIT_FILE_CASES]
)
def test_edit_file_pinned(
    tmp_path: Path, label: str, named: dict[str, Any], args: list[Any], result: Any
) -> None:
    ws = tmp_path / "ws"
    suite = file_and_shell_tools(ws)
    suite["edit_file"] = suite["edit_file"]._replace(run=_stateful(ws, suite["edit_file"].run))
    assert mask_root(observe(suite, "edit_file", at_root(named, ws)), ws) == (args, result)


_WRITE_FILE_CASES = table_rows(TABLE_FOLDER, "rest_of_suite", "write_file_cases", result=pair)


@pytest.mark.parametrize(
    ("label", "named", "args", "result"), _WRITE_FILE_CASES, ids=[c[0] for c in _WRITE_FILE_CASES]
)
def test_write_file_pinned(
    tmp_path: Path, label: str, named: dict[str, Any], args: list[Any], result: Any
) -> None:
    ws = tmp_path / "ws"
    suite = file_and_shell_tools(ws)
    suite["write_file"] = suite["write_file"]._replace(run=_stateful(ws, suite["write_file"].run))
    assert mask_root(observe(suite, "write_file", at_root(named, ws)), ws) == (args, result)
