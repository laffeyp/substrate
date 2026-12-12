# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The calculator example: add and mul as tools, and the two model steps that drive them.

`model_step` is the deterministic policy: a scripted list of (tool, arguments) calls, or add 2 and
3 then multiply the sum by 4. `walkthrough_model_step` hands the same tools to a real local model.
"""

from __future__ import annotations

from collections.abc import AsyncIterator
from typing import Any, Final

from msgspec import Struct

from substrate.agents.model_call import Responder
from substrate.agents.ollama.responder import OllamaResponder
from substrate.agents.tool_loop.events import FinalAnswer, ToolCall
from substrate.agents.tool_loop.model_step import (
    ModelStep,
    answer_text,
    step_input,
    stopped_answer,
    trailing_failures,
)
from substrate.agents.tool_loop.model_step import model_step as responder_model_step
from substrate.agents.tools.tool import Tool, ToolContext

TOOL_NAME_ADD: Final[str] = "add"
TOOL_NAME_MUL: Final[str] = "mul"
WALKTHROUGH_MODEL: Final[str] = "llama3.2:1b"
WALKTHROUGH_TASK: Final[str] = "Use the available tools to help."


class Add(Struct, frozen=True):
    """add's arguments, in the order of the recorded positional list. The `float` type states the
    schema's `number`; the body keeps `int()`, which owns the coercion."""

    a: float
    b: float


class Mul(Struct, frozen=True):
    """mul's arguments, in the order of the recorded positional list (see `Add`)."""

    a: float
    b: float


def _add(arguments: Add, context: ToolContext | None = None) -> int:
    return int(arguments.a) + int(arguments.b)


def _mul(arguments: Mul, context: ToolContext | None = None) -> int:
    return int(arguments.a) * int(arguments.b)


CALCULATOR: dict[str, Tool] = {
    "add": Tool(TOOL_NAME_ADD, "add(a, b) -> a+b", True, _add, args_type=Add),
    "mul": Tool(TOOL_NAME_MUL, "mul(a, b) -> a*b", True, _mul, args_type=Mul),
}


def model_step(script: list[tuple[str, list[Any]]] | None = None) -> ModelStep:
    """The deterministic model step: the `script` call by call, or the calculator's add then mul.
    The first failed tool call ends the run."""

    async def model(inp: Any) -> AsyncIterator[ToolCall | FinalAnswer]:
        step, results, final = step_input(inp)
        if final:
            yield FinalAnswer(text=answer_text(results), steps=step)
            return
        if trailing_failures(results):
            yield stopped_answer(results, step)
            return
        if script is not None:
            if step < len(script):
                tool, call_arguments = script[step]
                yield ToolCall(call_id=f"c{step}", tool=tool, args=list(call_arguments), step=step)
            else:
                yield FinalAnswer(text=answer_text(results), steps=step)
            return
        if step == 0:
            yield ToolCall(call_id="c0", tool="add", args=[2, 3], step=0)
        elif step == 1:
            yield ToolCall(call_id="c1", tool="mul", args=[results[-1].get("output", 0), 4], step=1)
        else:
            yield FinalAnswer(text=str(results[-1].get("output", "")), steps=step)

    return model


def walkthrough_model_step(
    task: str = WALKTHROUGH_TASK, responder: Responder | None = None
) -> ModelStep:
    """The calculator tools handed to a real model: `responder`, or Ollama's `llama3.2:1b`. A run
    built on it passes `deterministic=False`."""
    return responder_model_step(responder or OllamaResponder(WALKTHROUGH_MODEL), CALCULATOR, task)
