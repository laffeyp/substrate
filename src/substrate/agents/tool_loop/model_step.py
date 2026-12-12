# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The tool loop's model step: one turn of the model becomes a ToolCall or a FinalAnswer."""

from __future__ import annotations

from collections.abc import AsyncIterator, Callable, Mapping
from typing import Any

from substrate.agents.model_call import ModelRequest, Responder
from substrate.agents.model_capabilities import ToolCallingResponder
from substrate.agents.tool_loop.events import FinalAnswer, ToolCall
from substrate.agents.tools.tool import TOOL_NAME_BASH, Tool
from substrate.agents.tools.tool_arguments import ollama_tools, parse_tool_call, suite_describe

_MAX_CONSECUTIVE_FAILS = 3  # a real model gets room to self-correct; bail if it is clearly stuck

# Loop discipline handed to the model every turn. As an agentic lever this prose is inert (R-10,
# A/B-verified 2026-07-02: kimi-k2.6 verified its own code with or without it, qwen ignored it
# either way); what stops the write-spin is the structural guard in `tool_runner`. It stays as the
# cheap generative-escape carrier (the poem-refusal fix) and low-cost guidance.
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


def _last_bash_nonzero(results: list[dict[str, Any]]) -> bool:
    """True if the most recent `bash` the agent ran exited non-zero: the last thing it ran failed.
    The harness reads the record's real exit code and refuses to let a 'done' answer launder an
    unverified failure (R-11a: deepseek-v4-pro ran its code, got exit 1 twice, then declared
    'proven working'). The live view yields the tool output as a `mappingproxy`, not a plain dict,
    so the check is on `Mapping`."""
    for result in reversed(results):
        if result.get("tool") == TOOL_NAME_BASH and result.get("ok", True):
            output = result.get("output")
            return isinstance(output, Mapping) and int(output.get("exit", 0) or 0) != 0
    return False


def _answer_text(results: list[dict[str, Any]]) -> str:
    """The model's final text: the last successful output, or a note that there isn't one."""
    return (
        str(results[-1].get("output", ""))
        if results and results[-1].get("ok", True)
        else "no result"
    )


def _progress(results: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [
        {
            "tool": result.get("tool"),
            "ok": result.get("ok", True),
            "output": result.get("output", ""),
        }
        for result in results
    ]


def _trailing_failures(results: list[dict[str, Any]]) -> int:
    count = 0
    for result in reversed(results):
        if result.get("ok", True):
            break
        count += 1
    return count


def model_step(
    responder: Responder | None,
    tools: dict[str, Tool],
    task: str,
    *,
    walkthrough: bool = False,
    script: list[tuple[str, list[Any]]] | None = None,
) -> Callable[[Any], AsyncIterator[ToolCall | FinalAnswer]]:
    """The body of the loop's `model` Producer. A native tool-calling responder is handed the tool
    schemas; any other responder is handed a description of the tools and asked for a JSON call;
    `walkthrough=False` runs the deterministic policy instead, the `script` or the calculator."""

    async def model(inp: Any) -> AsyncIterator[ToolCall | FinalAnswer]:
        step = int(inp.get("step", 0)) if hasattr(inp, "get") else 0
        results = list(inp.get("results", [])) if hasattr(inp, "get") else []
        final = bool(inp.get("final", False)) if hasattr(inp, "get") else False
        if final:
            yield FinalAnswer(text=_answer_text(results), steps=step)
            return
        # A failed tool is an observation the model can act on, not a wall. The deterministic path
        # (no real model to reason) stops on the first failure. A real model gets room to react,
        # but a run of consecutive failures means it is stuck (qwen3-coder:480b kept re-issuing a
        # refused write on the arena's hangman build), so the loop bails with a truthful report.
        trailing_fails = _trailing_failures(results)
        if trailing_fails and (not walkthrough or trailing_fails >= _MAX_CONSECUTIVE_FAILS):
            yield FinalAnswer(
                text=f"stopped after {trailing_fails} failed tool call(s): "
                f"{results[-1].get('error', 'tool failed')}",
                steps=step,
            )
            return
        if walkthrough and responder is not None:
            if isinstance(responder, ToolCallingResponder):
                # native tool-calling: the tool schemas, the task and the results so far; the reply
                # is parsed as native `tool_calls` or as a JSON call in `content`.
                prompt = (
                    f"{task}\n\nTool results so far, in order: {_progress(results)}\n"
                    f"{_LOOP_DISCIPLINE}"
                )
                kind, chosen = parse_tool_call(
                    await responder.achat_tools(prompt, ollama_tools(tools)), tools
                )
                if kind == "tool":
                    name, call_arguments = chosen
                    yield ToolCall(
                        call_id=f"c{step}", tool=name, args=list(call_arguments), step=step
                    )
                    return
                # R-11a: a "done" answer after a non-zero bash exit is refused once and re-prompted;
                # if the model still insists, the answer is marked unverified.
                if _last_bash_nonzero(results):
                    firm = (
                        f"{prompt}\n\nDO NOT answer yet. Your last bash command exited NON-ZERO — "
                        "you have NOT verified success. Call a tool to fix the problem and re-run "
                        "it."
                    )
                    kind2, chosen2 = parse_tool_call(
                        await responder.achat_tools(firm, ollama_tools(tools)), tools
                    )
                    if kind2 == "tool":
                        name, call_arguments = chosen2
                        yield ToolCall(
                            call_id=f"c{step}", tool=name, args=list(call_arguments), step=step
                        )
                        return
                    yield FinalAnswer(
                        text=f"[unverified — last run exited non-zero] {chosen2}", steps=step
                    )
                    return
                yield FinalAnswer(text=str(chosen), steps=step)
                return
            # a text responder with no native tools-chat (a command-line model, any prompt->text
            # seam): describe the tools and ask for a JSON call or a plain-text final answer.
            prompt = (
                f"{task}\n\nTools you MAY use:\n{suite_describe(tools)}\n"
                f"Tool results so far, in order: {_progress(results)}\n{_LOOP_DISCIPLINE}\n"
                'Reply with EITHER a single JSON object {"name": "<tool>", "arguments": {...}} to '
                "call a tool, OR your final answer as plain text. Output only one of those."
            )
            reply = (await responder.respond(ModelRequest(prompt=prompt))).text
            kind, chosen = parse_tool_call({"content": reply, "tool_calls": []}, tools)
            if kind == "tool":
                name, call_arguments = chosen
                yield ToolCall(call_id=f"c{step}", tool=name, args=list(call_arguments), step=step)
            else:
                yield FinalAnswer(text=str(chosen), steps=step)
            return
        if script is not None:
            if step < len(script):
                tool, call_arguments = script[step]
                yield ToolCall(call_id=f"c{step}", tool=tool, args=list(call_arguments), step=step)
            else:
                yield FinalAnswer(text=_answer_text(results), steps=step)
            return
        if step == 0:
            yield ToolCall(call_id="c0", tool="add", args=[2, 3], step=0)
        elif step == 1:
            yield ToolCall(call_id="c1", tool="mul", args=[results[-1].get("output", 0), 4], step=1)
        else:
            yield FinalAnswer(text=str(results[-1].get("output", "")), steps=step)

    return model
