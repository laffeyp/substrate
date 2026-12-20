# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Builds the tool loop on a scripted model step, for the tests."""

from __future__ import annotations

from collections.abc import AsyncIterator, Callable
from pathlib import Path
from typing import Any

from substrate.installation.home import substrate_home
from substrate.tools.background_tasks import TaskTable
from substrate.tools.calculator import CALCULATOR
from substrate.tools.suite import file_and_shell_suite
from substrate.tools.tool import Tool
from substrate.topologies.tool_loop.events import FinalAnswer, ToolCall
from substrate.topologies.tool_loop.model_step import (
    ModelStep,
    answer_text,
    step_input,
    stopped_answer,
    trailing_failures,
)
from substrate.topologies.tool_loop.topology import tool_loop_topology
from substrate.topology.topology import Topology
from tests.support.shell_exclusions import SHELL_EXCLUSIONS

type Call = tuple[str, list[Any]]
type Script = Callable[[int, list[dict[str, Any]]], Call | None]

SUITE = file_and_shell_suite(
    Path("."),
    owner="test",
    tasks=TaskTable(substrate_home() / "bash"),
    environment_exclusions=SHELL_EXCLUSIONS,
)


def scripted_loop(
    *,
    script: list[Call] | None = None,
    tools: dict[str, Tool] = CALCULATOR,
    **options: Any,
) -> Topology:
    next_call = _add_then_multiply if script is None else _listed(script)
    return tool_loop_topology(model_step=_scripted_step(next_call), tools=tools, **options)


def _add_then_multiply(step: int, results: list[dict[str, Any]]) -> Call | None:
    if step == 0:
        return "add", [2, 3]
    if step == 1:
        return "mul", [results[-1]["output"], 4]
    return None


def _listed(calls: list[Call]) -> Script:
    return lambda step, _results: calls[step] if step < len(calls) else None


def _scripted_step(next_call: Script) -> ModelStep:

    async def model(inp: Any) -> AsyncIterator[ToolCall | FinalAnswer]:
        step, results, is_last = step_input(inp)
        if trailing_failures(results) and not is_last:
            yield stopped_answer(results, step)
            return
        call = None if is_last else next_call(step, results)
        if call is None:
            yield FinalAnswer(text=answer_text(results), steps=step)
            return
        tool, arguments = call
        yield ToolCall(call_id=f"c{step}", tool=tool, args=list(arguments), step=step)

    return model
