# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The old path of `substrate_tools.shell_tool`."""

from substrate_tools.shell_tool import (
    BASH_DEFAULT_TIMEOUT_S,
    BASH_MAX_TIMEOUT_S,
    Bash,
    BashOutput,
    BashStop,
    BashTasks,
    bash,
    bash_output,
    bash_stop,
    bash_tasks,
    kill_process_group,
)

__all__ = [
    "BASH_DEFAULT_TIMEOUT_S",
    "BASH_MAX_TIMEOUT_S",
    "Bash",
    "BashOutput",
    "BashStop",
    "BashTasks",
    "bash",
    "bash_output",
    "bash_stop",
    "bash_tasks",
    "kill_process_group",
]
