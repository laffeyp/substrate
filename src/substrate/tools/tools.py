# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The names of the delegate, run, review and build tools, and the launch variables a session's
shell does not inherit."""

from __future__ import annotations

from typing import Final

TOOL_NAME_DELEGATE: Final[str] = "delegate"
TOOL_NAME_RUN: Final[str] = "run"
TOOL_NAME_REVIEW: Final[str] = "review"
TOOL_NAME_BUILD: Final[str] = "build"


SUBSTRATE_LAUNCH_VARS: Final[frozenset[str]] = frozenset(
    {
        "SUBSTRATE_PYTHONHOME",
        "SUBSTRATE_HOME",
        "SUBSTRATE_TRACE_DIR",
        "SUBSTRATE_BOOT_ID",
        "SUBSTRATE_PARENT_PID",
    }
)
