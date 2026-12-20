# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The tool suite, task table, owner and recorded tables the tests of the tools share."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import Any, Final

from substrate.utils import substrate_home
from substrate_tools.background_tasks import TaskTable
from substrate_tools.calculator import CALCULATOR
from substrate_tools.suite import file_and_shell_suite
from substrate_tools.tool import Tool
from tests.support.shell_exclusions import SHELL_EXCLUSIONS

TASKS: Final[TaskTable] = TaskTable(substrate_home() / "bash")
OWNER: Final[str] = "test:tool_args_433"
TABLE_FOLDER: Final[Path] = Path(__file__).resolve().parents[1] / "fixtures" / "tool_args"


def file_and_shell_tools(
    workspace: Path, *, wrap: dict[str, Callable[[Any], Any]] | None = None
) -> dict[str, Tool]:
    suite = file_and_shell_suite(
        workspace, owner=OWNER, tasks=TASKS, environment_exclusions=SHELL_EXCLUSIONS
    )
    for name, wrapper in (wrap or {}).items():
        suite[name] = suite[name]._replace(run=wrapper)
    return suite


def every_tool(workspace: Path) -> dict[str, Tool]:
    return {**CALCULATOR, **file_and_shell_tools(workspace)}
