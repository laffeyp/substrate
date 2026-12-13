# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import Any, Final

from substrate.agents.tools.background_tasks import TaskTable
from substrate.agents.tools.suite import file_and_shell_suite
from substrate.agents.tools.tool import Tool
from substrate.home import substrate_home
from substrate.tools import SUBSTRATE_LAUNCH_VARS

TASKS: Final[TaskTable] = TaskTable(substrate_home() / "bash")
OWNER: Final[str] = "test:tool_args_433"


def file_and_shell_tools(
    workspace: Path, *, wrap: dict[str, Callable[[Any], Any]] | None = None
) -> dict[str, Tool]:
    suite = file_and_shell_suite(
        workspace, owner=OWNER, tasks=TASKS, environment_exclusions=SUBSTRATE_LAUNCH_VARS
    )
    for name, wrapper in (wrap or {}).items():
        suite[name] = suite[name]._replace(run=wrapper)
    return suite
