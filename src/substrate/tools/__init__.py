# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The tool names and suites the program composes from the agent library's tools.

The tools, their argument Structs and the background-task table are in `substrate.agents.tools`.
"""

from __future__ import annotations

from .tools import (
    CALCULATOR,
    TOOL_NAME_ADD,
    TOOL_NAME_BUILD,
    TOOL_NAME_DELEGATE,
    TOOL_NAME_LIST_APPLICATIONS,
    TOOL_NAME_LIST_RECORDS,
    TOOL_NAME_LIST_SESSIONS,
    TOOL_NAME_LIST_TOPOLOGIES,
    TOOL_NAME_MUL,
    TOOL_NAME_REVIEW,
    TOOL_NAME_RUN,
    TOOL_NAME_RUN_TOPOLOGY,
    TOOL_NAME_RUN_TOPOLOGY_POLL,
    TOOL_NAMES,
    Add,
    Mul,
    full_suite,
)

__all__ = [
    "Add",
    "Mul",
    "full_suite",
    "CALCULATOR",
    "TOOL_NAMES",
    "TOOL_NAME_ADD",
    "TOOL_NAME_MUL",
    "TOOL_NAME_DELEGATE",
    "TOOL_NAME_RUN",
    "TOOL_NAME_REVIEW",
    "TOOL_NAME_BUILD",
    "TOOL_NAME_LIST_RECORDS",
    "TOOL_NAME_LIST_SESSIONS",
    "TOOL_NAME_LIST_TOPOLOGIES",
    "TOOL_NAME_LIST_APPLICATIONS",
    "TOOL_NAME_RUN_TOPOLOGY",
    "TOOL_NAME_RUN_TOPOLOGY_POLL",
]
