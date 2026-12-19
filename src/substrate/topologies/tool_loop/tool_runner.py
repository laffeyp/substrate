# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The tool loop's tool runner: one ToolCall becomes one ToolResult on the record."""

from __future__ import annotations

import asyncio
import os
from collections.abc import AsyncIterator, Callable
from pathlib import Path
from typing import Any

from substrate.topologies.tool_loop.events import ToolCallOrigin, ToolProgress, ToolResult
from substrate.tools.tool import (
    TOOL_NAME_READ_FILE,
    TOOL_NAME_WRITE_FILE,
    Tool,
    ToolContext,
)
from substrate.tools.tool_arguments import (
    ARGUMENT_ERROR_KEY,
    decode_arguments,
    required_parameters,
)
from substrate.tools.utils import resolve_path
from substrate.encoding import canonical_bytes
from substrate.utils import describe_error
from substrate.topology.run_result import CURRENT_RUNTIME, current_record_root

_MAX_RESULT_BYTES = 48_000


def emit_tool_progress(
    *,
    call_id: str,
    tool: str,
    step: int,
    chunk: str,
    offset: int,
    eof: bool = False,
) -> None:
    runtime = CURRENT_RUNTIME.get()
    if runtime is None:
        return
    loop = runtime.loop
    if loop is None:
        return
    event = ToolProgress(call_id=call_id, tool=tool, step=step, chunk=chunk, offset=offset, eof=eof)
    loop.call_soon_threadsafe(runtime.inject_event, event)


def build_tool_context(
    call_id: str, tool: str, step: int, cancel_hooks: list[Callable[[], None]]
) -> ToolContext:

    def report_progress(chunk: str, *, offset: int, eof: bool) -> None:
        emit_tool_progress(
            call_id=call_id, tool=tool, step=step, chunk=chunk, offset=offset, eof=eof
        )

    record_root = current_record_root()
    return ToolContext(
        runtime=CURRENT_RUNTIME.get(),
        record_root=str(record_root) if record_root is not None else None,
        call_id=call_id,
        report_progress=report_progress,
        on_cancel=cancel_hooks.append,
    )


def _refusal(origin: str, call_id: str, tool: str, step: int, error: str) -> ToolResult:
    return ToolResult(
        origin=origin, call_id=call_id, tool=tool, output="", step=step, ok=False, error=error
    )


def _capped_output(tool: str, output: Any, size: int, arguments: list[Any]) -> Any:
    if tool == TOOL_NAME_READ_FILE and isinstance(output, str) and arguments:
        lines = output.split("\n")
        kept: list[str] = []
        running = 0
        for line in lines:
            needed = len(canonical_bytes(line))
            if running + needed > _MAX_RESULT_BYTES - 200:
                break
            kept.append(line)
            running += needed
        last_line_number = 0
        if kept:
            head = kept[-1].split("\t", 1)[0]
            if head.isdigit():
                last_line_number = int(head)
        remaining = max(len(lines) - len(kept), 0)
        marker = (
            f"… {remaining} more line(s); "
            f"{TOOL_NAME_READ_FILE}({arguments[0]!r}, {last_line_number + 1}) for the rest"
        )
        return "\n".join([*kept, marker])
    return f"[{tool} output was {size} bytes — too large to inline; narrow the request]"


def _written_file(entry: Tool, path_argument: Any) -> Path:
    return Path(os.path.abspath(resolve_path(entry.workspace or Path(), path_argument)))


def tool_runner(tools: dict[str, Tool]) -> Callable[[], Any]:
    state: dict[str, tuple[Path, str] | None] = {"previous_write": None}

    async def run_tool(inp: Any) -> AsyncIterator[ToolResult]:
        tool = str(inp.get("tool")) if hasattr(inp, "get") else ""
        arguments = list(inp.get("args", [])) if hasattr(inp, "get") else []
        call_id = str(inp.get("call_id", "?")) if hasattr(inp, "get") else "?"
        step = int(inp.get("step", 0)) if hasattr(inp, "get") else 0
        origin = (
            str(inp.get("origin", ToolCallOrigin.REPLY))
            if hasattr(inp, "get")
            else ToolCallOrigin.REPLY
        )
        previous_write = state["previous_write"]
        state["previous_write"] = None
        entry = tools.get(tool)
        if entry is None:
            yield _refusal(origin, call_id, tool, step, f"unknown tool '{tool}'")
            return
        if (
            len(arguments) == 1
            and isinstance(arguments[0], dict)
            and ARGUMENT_ERROR_KEY in arguments[0]
        ):
            yield _refusal(origin, call_id, tool, step, str(arguments[0][ARGUMENT_ERROR_KEY]))
            return
        missing = required_parameters(tool, tools)[len(arguments) :]
        if missing:
            yield _refusal(
                origin,
                call_id,
                tool,
                step,
                f"{tool}: missing required argument(s): {', '.join(missing)}",
            )
            return
        if (
            tool == TOOL_NAME_WRITE_FILE
            and arguments
            and previous_write is not None
            and _written_file(entry, arguments[0]) == previous_write[0]
        ):
            yield _refusal(
                origin,
                call_id,
                tool,
                step,
                f"you already wrote {previous_write[1]} and have not run or read it — run it "
                "(bash) or read it to verify before writing it again",
            )
            state["previous_write"] = previous_write
            return
        try:
            cancel_hooks: list[Callable[[], None]] = []
            tool_context = build_tool_context(call_id, tool, step, cancel_hooks)
            try:
                output = await asyncio.to_thread(
                    entry.run, decode_arguments(entry, arguments), tool_context
                )
            except asyncio.CancelledError:
                for hook in list(cancel_hooks):
                    try:
                        hook()
                    except Exception:  # noqa: BLE001, S110 — a failed stop must not skip the rest
                        pass
                raise
            raw = canonical_bytes(output)
        except Exception as exc:  # noqa: BLE001 — bad arguments, IO or non-encodable output
            yield _refusal(origin, call_id, tool, step, f"{describe_error(exc)}")
            return
        if len(raw) > _MAX_RESULT_BYTES:
            output = _capped_output(tool, output, len(raw), arguments)
        if tool == TOOL_NAME_WRITE_FILE and arguments:
            state["previous_write"] = (_written_file(entry, arguments[0]), str(arguments[0]))
        yield ToolResult(
            call_id=call_id, tool=tool, output=output, step=step, ok=True, origin=origin
        )

    return lambda: run_tool
