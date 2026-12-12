# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The tool loop driven by the calculator example's deterministic model step: a `script` of
(tool, arguments) calls, or add then mul."""

from __future__ import annotations

from typing import Any

from examples.tool_loop import calculator
from substrate.agents.tool_loop.topology import tool_loop_topology
from substrate.agents.tools.tool import Tool
from substrate.kernel.topology import Topology


def scripted_loop(
    *,
    script: list[tuple[str, list[Any]]] | None = None,
    tools: dict[str, Tool] = calculator.CALCULATOR,
    **options: Any,
) -> Topology:
    return tool_loop_topology(model_step=calculator.model_step(script), tools=tools, **options)
