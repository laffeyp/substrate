# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""A model step that calls no model: it makes the tool calls of a script, one for each step."""

from __future__ import annotations

from collections.abc import AsyncIterator, Callable, Mapping, Sequence
from typing import Any

from substrate.topologies.tool_loop import FinalAnswer, ToolCall
from substrate.topologies.tool_loop.model_step import (
    ModelStep,
    answer_text,
    step_input,
    stopped_answer,
    trailing_failures,
)

type Call = tuple[str, Sequence[object]]
type Results = Sequence[Mapping[str, Any]]
type Script = Callable[[int, Results], Call | None]


def listed(calls: Sequence[Call]) -> Script:
    return lambda step, _results: calls[step] if step < len(calls) else None


def add_then_multiply(step: int, results: Results) -> Call | None:
    if step == 0:
        return "add", [2, 3]
    if step == 1:
        return "mul", [results[-1]["output"], 4]
    return None


def scripted_step(script: Script = add_then_multiply) -> ModelStep:

    async def model(given: Mapping[str, Any]) -> AsyncIterator[ToolCall | FinalAnswer]:
        step, results, is_last = step_input(given)
        if trailing_failures(results) and not is_last:
            yield stopped_answer(results, step)
            return
        call = None if is_last else script(step, results)
        if call is None:
            yield FinalAnswer(text=answer_text(results), steps=step)
            return
        tool, arguments = call
        yield ToolCall(call_id=f"c{step}", tool=tool, args=list(arguments), step=step)

    return model
