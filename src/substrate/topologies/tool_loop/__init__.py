# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The tool loop's bundled demo: the calculator suite as the default tools.

The loop is `substrate.agents.tool_loop.topology`; this package also holds its committed CI record,
the record-reading tools and the agency scorer.
"""

from __future__ import annotations

from typing import Any

from substrate.agents.model_call import Responder
from substrate.agents.tool_loop import topology
from substrate.agents.tools.tool import Tool
from substrate.kernel.topology import Topology
from substrate.tools import CALCULATOR


def tool_loop_topology(
    *,
    model: Responder | None = None,
    script: list[tuple[str, list[Any]]] | None = None,
    max_steps: int = 4,
    walkthrough: bool = False,
    deterministic: bool = True,
    tools: dict[str, Tool] | None = None,
    task: str | None = None,
) -> Topology:
    return topology.tool_loop_topology(
        model=model,
        script=script,
        max_steps=max_steps,
        walkthrough=walkthrough,
        deterministic=deterministic,
        tools=tools if tools is not None else CALCULATOR,
        task=task,
    )
