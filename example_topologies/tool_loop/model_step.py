# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The tool loop's model step: one turn of the model becomes a ToolCall or a FinalAnswer."""

from __future__ import annotations

from collections.abc import AsyncIterator, Callable, Mapping, Sequence
from typing import Any

from msgspec import Struct, convert

from substrate_language_models.model_call import ModelRequest, Responder
from substrate_language_models.model_capabilities import ToolCallingResponder
from substrate_tools.tool import TOOL_NAME_BASH, Tool
from substrate_tools.tool_arguments import describe_suite, ollama_tools, parse_tool_call

from .events import FinalAnswer, ToolCall, ToolResult

_MAX_CONSECUTIVE_FAILS = 3
_UNVERIFIED_MARK = "[unverified — last run exited non-zero] "

type ModelStep = Callable[[Any], AsyncIterator[ToolCall | FinalAnswer]]

_LOOP_DISCIPLINE = (
    "Work the task one step at a time. Each turn, read the results above — they are the record of "
    "what has actually happened — and choose your next move from that, not from what you meant to "
    "do:\n"
    "- If an action already succeeded above, it is done. Do not repeat it — move on: read, run, or "
    "edit.\n"
    "- A failed result (ok=false) is information, not a wall: read the error and correct your next "
    "call.\n"
    "- Writing code is not the same as it working. After you create or change code, RUN it and "
    "read the real output before you call anything done.\n"
    "- Report what actually happened, failures included; do not claim success you have not "
    "observed.\n"
    "- A purely generative ask (write a poem, explain, converse) needs no tool — just answer.\n"
    "- When the task is done and verified, stop and give a concise final answer."
)


class StepInput(Struct, frozen=True):
    step: int = 0
    results: tuple[ToolResult, ...] = ()
    final: bool = False


def step_input(given: Mapping[str, object] | None) -> StepInput:
    return StepInput() if given is None else convert(given, StepInput)


def model_step(responder: Responder, tools: dict[str, Tool], task: str) -> ModelStep:
    async def model(given: dict[str, object]) -> AsyncIterator[ToolCall | FinalAnswer]:
        asked = step_input(given)
        if asked.final:
            yield await _wrap_up(responder, task, asked)
        elif trailing_failures(asked.results) >= _MAX_CONSECUTIVE_FAILS:
            yield stopped_answer(asked.results, asked.step)
        elif isinstance(responder, ToolCallingResponder):
            yield await _native_step(responder, tools, task, asked)
        else:
            yield await _text_step(responder, tools, task, asked)

    return model


def answer_text(results: Sequence[ToolResult]) -> str:
    return str(results[-1].output) if results and results[-1].ok else "no result"


def trailing_failures(results: Sequence[ToolResult]) -> int:
    count = 0
    for result in reversed(results):
        if result.ok:
            break
        count += 1
    return count


def stopped_answer(results: Sequence[ToolResult], step: int) -> FinalAnswer:
    failed = trailing_failures(results)
    return FinalAnswer(
        text=f"stopped after {failed} failed tool call(s): {results[-1].error}", steps=step
    )


async def _wrap_up(responder: Responder, task: str, asked: StepInput) -> FinalAnswer:
    prompt = (
        f"{_told(task, asked.results)}\n"
        "The step budget is spent and no tool can be called. Answer in plain text from "
        "the results above, and say what is unfinished."
    )
    reply = await responder.respond(ModelRequest(prompt=prompt))
    mark = _UNVERIFIED_MARK if _last_command_failed(asked.results) else ""
    return FinalAnswer(text=f"{mark}{reply.text}", steps=asked.step)


async def _native_step(
    responder: ToolCallingResponder, tools: dict[str, Tool], task: str, asked: StepInput
) -> ToolCall | FinalAnswer:
    prompt = f"{_told(task, asked.results)}\n{_LOOP_DISCIPLINE}"
    message = await responder.achat_tools(prompt, ollama_tools(tools))
    chosen = _chosen_move(message, tools, asked.step)
    if isinstance(chosen, ToolCall) or not _last_command_failed(asked.results):
        return chosen
    firm = (
        f"{prompt}\n\nDO NOT answer yet. Your last bash command exited NON-ZERO — "
        "you have NOT verified success. Call a tool to fix the problem and re-run it."
    )
    message = await responder.achat_tools(firm, ollama_tools(tools))
    chosen = _chosen_move(message, tools, asked.step)
    if isinstance(chosen, ToolCall):
        return chosen
    return FinalAnswer(text=f"{_UNVERIFIED_MARK}{chosen.text}", steps=asked.step)


async def _text_step(
    responder: Responder, tools: dict[str, Tool], task: str, asked: StepInput
) -> ToolCall | FinalAnswer:
    prompt = (
        f"{task}\n\nTools you MAY use:\n{describe_suite(tools)}\n"
        f"Tool results so far, in order: {_progress(asked.results)}\n{_LOOP_DISCIPLINE}\n"
        'Reply with EITHER a single JSON object {"name": "<tool>", "arguments": {...}} to '
        "call a tool, OR your final answer as plain text. Output only one of those."
    )
    reply = await responder.respond(ModelRequest(prompt=prompt))
    return _chosen_move({"content": reply.text, "tool_calls": []}, tools, asked.step)


def _chosen_move(
    message: dict[str, object], tools: dict[str, Tool], step: int
) -> ToolCall | FinalAnswer:
    kind, chosen = parse_tool_call(message, tools)
    if kind != "tool":
        return FinalAnswer(text=str(chosen), steps=step)
    name, arguments = chosen
    return ToolCall(call_id=f"c{step}", tool=name, args=list(arguments), step=step)


def _told(task: str, results: Sequence[ToolResult]) -> str:
    return f"{task}\n\nTool results so far, in order: {_progress(results)}"


def _progress(results: Sequence[ToolResult]) -> list[dict[str, object]]:
    return [{"tool": result.tool, "ok": result.ok, "output": result.output} for result in results]


def _last_command_failed(results: Sequence[ToolResult]) -> bool:
    ran = (result for result in reversed(results) if result.tool == TOOL_NAME_BASH and result.ok)
    last = next(ran, None)
    if last is None or not isinstance(last.output, Mapping):
        return False
    return int(last.output.get("exit", 0) or 0) != 0
