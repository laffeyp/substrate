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

from substrate.agents.model_call import Responder
from substrate.agents.tool_loop.events import FinalAnswer, ToolCall, ToolResult
from substrate.agents.tool_loop.model_step import model_step
from substrate.agents.tool_loop.tool_runner import tool_runner
from substrate.agents.tools.tool import Tool
from substrate.kernel.names import ViewName
from substrate.kernel.producer import Producer
from substrate.kernel.termination import quiescence
from substrate.kernel.topology import Initial, Topology
from substrate.kernel.trigger import Ctx, PerEvent, Trigger
from substrate.kernel.view import View
from substrate.termination import any_of, threshold_count
from substrate.views import KindBuffer


class _Vocab(StrEnum):
    """The names this topology pins to the committed record, because each is a contract on it (a
    derived name would move it). The `tool` Producer kind (its body `run_tool` derives `run-tool`,
    the same string as the run-tool Trigger); the three Trigger ids (`substrate.RunStarted`
    topology descriptor + `substrate.TriggerFired.trigger_id`); the `results` View (on the
    descriptor). The `model` Producer kind derives from its body `model`, so it is not pinned."""

    TOOL = "tool"
    RUN_TOOL = "run-tool"
    CONTINUE = "continue"
    WRAP_UP = "wrap-up"
    RESULTS = "results"


def tool_loop_topology(
    *,
    model: Responder | None = None,
    script: list[tuple[str, list[Any]]] | None = None,
    max_steps: int = 4,
    walkthrough: bool = False,
    deterministic: bool = True,
    tools: dict[str, Tool],
    task: str | None = None,
) -> Topology:
    """Build the tool-using loop as a frozen typed `Topology`. The `model` emits a ToolCall or a
    FinalAnswer; the named `tool` runs and its ToolResult re-fires the model with the result
    appended, until a FinalAnswer lands. The loop is bounded by `max_steps`: at the budget the model
    is fired once more with tools disabled so the run always ends on a FinalAnswer. CI uses a
    deterministic calculator agent (or a `script` of (tool, arguments) calls as a test hook);
    `walkthrough=True` swaps in a real local model.

    Names derive from the code, except the five that are a contract on the record, which pin to
    `_Vocab`. The `tool` Producer keeps `previous_write` across its firings (the anti-spin guard),
    so it is declared with the `state=` form: a per-run factory whose body is shared across that
    run's firings."""
    from substrate.agents.ollama.responder import OllamaResponder

    responder = (model or OllamaResponder("llama3.2:1b")) if walkthrough else model
    # The run is deterministic only if every tool is pure and it is not the walkthrough path: a
    # real model is not author-deterministic, so a walkthrough is never stamped deterministic.
    det = deterministic and not walkthrough and all(t.deterministic for t in tools.values())

    model_producer: Producer[Any, Any] = Producer(
        model_step(
            responder,
            tools,
            task or "Use the available tools to help.",
            walkthrough=walkthrough,
            script=script,
        ),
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

    # The running transcript of tool results. The decode is identity (raw payload dicts): the model
    # and tool bodies index the results as dicts, so a typed decode would break them.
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
