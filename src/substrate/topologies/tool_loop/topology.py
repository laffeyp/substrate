# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The old name of `example_topologies.tool_loop.ToolLoop`, a function that returns the class."""

from __future__ import annotations

from example_topologies.tool_loop import ModelStep, ToolLoop
from substrate_tools.tool import Tool


def tool_loop_topology(
    *,
    model_step: ModelStep,
    tools: dict[str, Tool],
    max_steps: int = 4,
    deterministic: bool = True,
) -> ToolLoop:
    return ToolLoop(
        model_step=model_step, tools=tools, max_steps=max_steps, deterministic=deterministic
    )
