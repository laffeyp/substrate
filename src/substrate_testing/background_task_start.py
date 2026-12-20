# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Starts a shell command in the background through a suite's bash tool, for tests."""

from __future__ import annotations

from typing import Any


def start_background_task(suite: dict[str, Any], cmd: str = "sleep 30") -> str:
    bash = suite["bash"]
    return str(bash.run(bash.args_type(cmd, run_in_background=True))["task_id"])
