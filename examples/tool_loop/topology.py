# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""A model calls the calculator's tools, reads each result, and answers when it is done."""

from __future__ import annotations

from substrate import Topology
from substrate.models.model_call import Responder
from substrate.tools.calculator import CALCULATOR
from substrate.topologies.tool_loop import tool_loop_topology
from substrate.topologies.tool_loop.model_step import model_step


class ToolLoop(Topology):
    def __init__(
        self, task: str, *, model: Responder, max_steps: int = 4, deterministic: bool = False
    ) -> None:
        if max_steps < 1:
            raise ValueError(f"max_steps must be >= 1, got {max_steps}")
        loop = tool_loop_topology(
            model_step=model_step(model, CALCULATOR, task),
            tools=CALCULATOR,
            max_steps=max_steps,
            deterministic=deterministic,
        )
        super().__init__(includes=(loop,), initial=loop.initial, termination=loop.termination)
