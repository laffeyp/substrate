# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The tool loop driven by the calculator example's deterministic model step: a `script` of
(tool, arguments) calls, or add then mul."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from examples.tool_loop import calculator
from substrate.agents.testing.calculator import CALCULATOR
from substrate.agents.tool_loop.topology import tool_loop_topology
from substrate.agents.tools.background_tasks import TaskTable
from substrate.agents.tools.suite import file_and_shell_suite
from substrate.agents.tools.tool import Tool
from substrate.home import substrate_home
from substrate.kernel.topology import Topology
from tests.support.shell_exclusions import SHELL_EXCLUSIONS

SUITE = file_and_shell_suite(
    Path("."),
    owner="test",
    tasks=TaskTable(substrate_home() / "bash"),
    environment_exclusions=SHELL_EXCLUSIONS,
)


def scripted_loop(
    *,
    script: list[tuple[str, list[Any]]] | None = None,
    tools: dict[str, Tool] = CALCULATOR,
    **options: Any,
) -> Topology:
    return tool_loop_topology(model_step=calculator.model_step(script), tools=tools, **options)
