# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Starts a shell command in the background through a suite's bash tool, for tests."""

from __future__ import annotations

from substrate_tools.shell_tool import Bash
from substrate_tools.tool import TOOL_NAME_BASH, Tool


def start_background_task(suite: dict[str, Tool], command: str = "sleep 30") -> str:
    started = suite[TOOL_NAME_BASH].run(Bash(command, run_in_background=True), None)
    return str(started["task_id"])
