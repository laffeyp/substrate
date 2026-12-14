# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The tool-using loop as a frozen Topology: model -> tool -> model, until a FinalAnswer.

The `model` Producer reads the task and the tool results so far and emits a `ToolCall` (it wants a
tool run) or a `FinalAnswer`. A Trigger starts the `tool` Producer on each ToolCall; the
`ToolResult` re-fires the model with the result appended. Each model call and each tool call is its
own Producer firing, so every step is independently inspectable and replayable on the record.

A failed tool is an observation, not a crash: an unknown tool, a bad call or a non-encodable result
is a typed `ToolResult` with `ok=False` and an `error` the model reads. The step budget ends
gracefully: at `max_steps` the loop fires the model once more with tools disabled (`final=True`) so
the run ends on a `FinalAnswer`, never a silent quiescence stop.
"""

from __future__ import annotations

from enum import StrEnum
from typing import Any

from substrate.topologies.tool_loop.events import FinalAnswer, ToolCall, ToolResult
from substrate.topologies.tool_loop.model_step import ModelStep
from substrate.topologies.tool_loop.tool_runner import tool_runner
from substrate.tools.tool import Tool
from substrate._support.names import ViewName
from substrate.producer.definition import Producer
from substrate.termination.policy import quiescence
from substrate.topology.definition import Initial, Topology
from substrate.trigger.context import Ctx
from substrate.trigger import PerEvent, Trigger
from substrate.view.definition import View
from substrate.termination.recipes import any_of, threshold_count
from substrate.view.standard import KindBuffer


class _Vocab(StrEnum):
    TOOL = "tool"
    RUN_TOOL = "run-tool"
    CONTINUE = "continue"
    WRAP_UP = "wrap-up"
    RESULTS = "results"


def tool_loop_topology(
    *,
    model_step: ModelStep,
    tools: dict[str, Tool],
    max_steps: int = 4,
    deterministic: bool = True,
) -> Topology:
    det = deterministic and all(t.deterministic for t in tools.values())

    model_producer: Producer[Any, Any] = Producer(
        model_step,
        (ToolCall, FinalAnswer),
        deterministic=det,
    )

    run_tools = tool_runner(tools)

    def tool_state() -> Any:
        return run_tools()

    tool_producer: Producer[Any, Any] = Producer(
        tool_state(),
        (ToolResult,),
        name=_Vocab.TOOL,
        deterministic=det,
        state=tool_state,
    )

    results_view: View[list[dict[str, Any]]] = View(
        ViewName(_Vocab.RESULTS.value),
        lambda: KindBuffer("ToolResult"),
        lambda raw: list(raw),
    )

    def within_budget(c: Ctx[ToolResult]) -> bool:
        return c.event.step + 1 < max_steps

    def at_budget(c: Ctx[ToolResult]) -> bool:
        return c.event.step + 1 >= max_steps

    def continue_input(c: Ctx[ToolResult], *, final: bool) -> dict[str, Any]:
        return {"step": c.event.step + 1, "results": list(c[results_view]), "final": final}

    run_tool: Trigger[ToolCall, Any] = Trigger(
        on=ToolCall,
        start=tool_producer,
        input=lambda c: {
            "call_id": c.event.call_id,
            "tool": c.event.tool,
            "args": list(c.event.args),
            "step": c.event.step,
        },
        policy=PerEvent(),
        name=_Vocab.RUN_TOOL,
    )
    continue_loop: Trigger[ToolResult, Any] = Trigger(
        on=ToolResult,
        start=model_producer,
        when=within_budget,
        input=lambda c: continue_input(c, final=False),
        policy=PerEvent(),
        name=_Vocab.CONTINUE,
    )
    wrap_up: Trigger[ToolResult, Any] = Trigger(
        on=ToolResult,
        start=model_producer,
        when=at_budget,
        input=lambda c: continue_input(c, final=True),
        policy=PerEvent(),
        name=_Vocab.WRAP_UP,
    )

    return Topology(
        producers=(model_producer, tool_producer),
        views=(results_view,),
        triggers=(run_tool, continue_loop, wrap_up),
        initial=(Initial(model_producer, {"step": 0, "results": [], "final": False}),),
        termination=any_of(
            threshold_count("FinalAnswer", 1),
            quiescence(),
        ),
    )
