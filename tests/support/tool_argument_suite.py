# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The file-and-shell tool suite, task table and owner the tool-argument tests run against."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import Any, Final

from substrate.tools.background_tasks import TaskTable
from substrate.tools.suite import file_and_shell_suite
from substrate.tools.tool import Tool
from substrate.installation.home import substrate_home
from tests.support.shell_exclusions import SHELL_EXCLUSIONS

TASKS: Final[TaskTable] = TaskTable(substrate_home() / "bash")
OWNER: Final[str] = "test:tool_args_433"


def file_and_shell_tools(
    workspace: Path, *, wrap: dict[str, Callable[[Any], Any]] | None = None
) -> dict[str, Tool]:
    suite = file_and_shell_suite(
        workspace, owner=OWNER, tasks=TASKS, environment_exclusions=SHELL_EXCLUSIONS
    )
    for name, wrapper in (wrap or {}).items():
        suite[name] = suite[name]._replace(run=wrapper)
    return suite
