# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The repeated-write guard in `tool_runner` compares the file a write lands on, not its name:
`a/main.py` then `b/main.py` are two files; `a/main.py` then `./a/../a/main.py` is one."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from substrate.agents.tool_loop.events import ToolResult
from substrate.agents.tool_loop.tool_runner import tool_runner
from substrate.agents.tools.background_tasks import TaskTable
from substrate.agents.tools.suite import file_and_shell_suite
from substrate.agents.tools.tool import Tool


def _suite(root: Path) -> dict[str, Tool]:
    return file_and_shell_suite(
        root, owner="test", tasks=TaskTable(root / "bash"), environment_exclusions=frozenset()
    )


async def _writes(tools: dict[str, Tool], *paths: str) -> list[ToolResult]:
    run_tool = tool_runner(tools)()
    results: list[ToolResult] = []
    for step, path in enumerate(paths):
        inp: dict[str, Any] = {
            "tool": "write_file",
            "args": [path, "x = 1\n"],
            "call_id": f"c{step}",
            "step": step,
        }
        results.extend([result async for result in run_tool(inp)])
    return results


async def test_the_same_file_name_in_two_folders_is_two_files(tmp_path: Path) -> None:
    results = await _writes(_suite(tmp_path), "a/main.py", "b/main.py")
    assert [r.ok for r in results] == [True, True]
    assert (tmp_path / "a" / "main.py").exists() and (tmp_path / "b" / "main.py").exists()


async def test_the_same_path_twice_in_a_row_is_refused(tmp_path: Path) -> None:
    results = await _writes(_suite(tmp_path), "a/main.py", "a/main.py")
    assert [r.ok for r in results] == [True, False]
    assert "already wrote a/main.py" in results[1].error


async def test_another_spelling_of_the_same_path_is_refused(tmp_path: Path) -> None:
    results = await _writes(
        _suite(tmp_path), "a/main.py", "./a/../a/main.py", str(tmp_path / "a" / "main.py")
    )
    assert [r.ok for r in results] == [True, False, False]


async def test_a_refused_write_keeps_the_guard_armed(tmp_path: Path) -> None:
    results = await _writes(_suite(tmp_path), "a/main.py", "a/main.py", "a/main.py", "b/main.py")
    assert [r.ok for r in results] == [True, False, False, True]


async def test_a_path_the_filesystem_refuses_is_a_failed_result_not_a_crash(tmp_path: Path) -> None:
    results = await _writes(_suite(tmp_path), "a/main.py", "bad\0name", "a/main.py")
    assert [r.ok for r in results] == [True, False, True]
