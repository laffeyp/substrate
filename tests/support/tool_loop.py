# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Builds the tool loop on a scripted model step, for the tests."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from examples.tool_loop.script import Call, add_then_multiply, listed, scripted_step
from substrate.installation.home import substrate_home
from substrate.tools.background_tasks import TaskTable
from substrate.tools.calculator import CALCULATOR
from substrate.tools.suite import file_and_shell_suite
from substrate.tools.tool import Tool
from substrate.topologies.tool_loop.topology import tool_loop_topology
from substrate.topology.topology import Topology
from tests.support.shell_exclusions import SHELL_EXCLUSIONS

SUITE = file_and_shell_suite(
    Path("."),
    owner="test",
    tasks=TaskTable(substrate_home() / "bash"),
    environment_exclusions=SHELL_EXCLUSIONS,
)


def scripted_loop(
    *,
    script: list[Call] | None = None,
    tools: dict[str, Tool] = CALCULATOR,
    **options: Any,
) -> Topology:
    next_call = add_then_multiply if script is None else listed(script)
    return tool_loop_topology(model_step=scripted_step(next_call), tools=tools, **options)
