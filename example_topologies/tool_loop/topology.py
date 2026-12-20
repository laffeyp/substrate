# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The tool-using loop as a Topology: model -> tool -> model, until a FinalAnswer.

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

from collections.abc import AsyncIterator, Callable
from contextlib import aclosing
from enum import StrEnum
from typing import Any

from msgspec import convert
from msgspec.structs import asdict

from substrate import (
    Ctx,
    Initial,
    Predicate,
    Producer,
    Topology,
    Trigger,
    any_of,
    kind_buffer,
    quiescence,
    threshold_count,
)
from substrate_tools import Tool, ToolOutcome, ToolOutput, ToolRunner

from .events import FinalAnswer, ToolCall, ToolProgress, ToolResult
from .model_step import ModelStep

type ToolBody = Callable[[dict[str, object]], AsyncIterator[ToolProgress | ToolResult]]


class _Vocab(StrEnum):
    TOOL = "tool"
    RUN_TOOL = "run-tool"
    CONTINUE = "continue"
    WRAP_UP = "wrap-up"
    RESULTS = "results"


_RESULTS = kind_buffer(ToolResult, _Vocab.RESULTS)


class ToolLoop(Topology):
    def __init__(
        self,
        *,
        model_step: ModelStep,
        tools: dict[str, Tool],
        max_steps: int = 4,
        deterministic: bool = True,
    ) -> None:
        repeatable = deterministic and all(tool.deterministic for tool in tools.values())
        model: Producer[Any, Any] = Producer(
            model_step, (ToolCall, FinalAnswer), deterministic=repeatable
        )
        body_of_a_run = _tool_body_for_each_run(tools)
        tool: Producer[Any, Any] = Producer(
            body_of_a_run(),
            (ToolProgress, ToolResult),
            name=_Vocab.TOOL,
            deterministic=repeatable,
            state=body_of_a_run,
        )

        def has_steps_left(context: Ctx[ToolResult]) -> bool:
            return context.event.step + 1 < max_steps

        steps_left = Predicate(has_steps_left)
        super().__init__(
            producers=(model, tool),
            views=(_RESULTS,),
            triggers=(
                Trigger(
                    on=ToolCall,
                    start=tool,
                    input=lambda context: asdict(context.event),
                    name=_Vocab.RUN_TOOL,
                ),
                Trigger(
                    on=ToolResult,
                    start=model,
                    when=steps_left,
                    input=lambda context: _next_step(context, final=False),
                    name=_Vocab.CONTINUE,
                ),
                Trigger(
                    on=ToolResult,
                    start=model,
                    when=~steps_left,
                    input=lambda context: _next_step(context, final=True),
                    name=_Vocab.WRAP_UP,
                ),
            ),
            initial=(Initial(model, {"step": 0, "results": [], "final": False}),),
            termination=any_of(threshold_count(FinalAnswer.__name__, 1), quiescence()),
        )


def _next_step(context: Ctx[ToolResult], *, final: bool) -> dict[str, object]:
    return {"step": context.event.step + 1, "results": list(context[_RESULTS]), "final": final}


def _tool_body_for_each_run(tools: dict[str, Tool]) -> Callable[[], ToolBody]:
    def body_of_a_run() -> ToolBody:
        runner = ToolRunner(tools)

        async def run_tool(given: dict[str, object]) -> AsyncIterator[ToolProgress | ToolResult]:
            call = convert(given, ToolCall)
            async with aclosing(runner.run(call.tool, call.args, call.call_id)) as pieces:
                async for piece in pieces:
                    yield _event_of(call, piece)

        return run_tool

    return body_of_a_run


def _event_of(call: ToolCall, piece: ToolOutput | ToolOutcome) -> ToolProgress | ToolResult:
    if isinstance(piece, ToolOutput):
        return ToolProgress(
            call_id=call.call_id,
            tool=call.tool,
            step=call.step,
            chunk=piece.chunk,
            offset=piece.offset,
            eof=piece.eof,
        )
    return ToolResult(
        call_id=call.call_id,
        tool=call.tool,
        output=piece.output,
        step=call.step,
        ok=piece.ok,
        error=piece.error,
    )
