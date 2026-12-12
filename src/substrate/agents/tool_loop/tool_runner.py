# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The tool loop's tool runner: one ToolCall becomes one ToolResult on the record."""

from __future__ import annotations

import asyncio
import os
from collections.abc import AsyncIterator, Callable
from pathlib import Path
from typing import Any

from substrate.agents.tool_loop.events import ToolCallOrigin, ToolProgress, ToolResult
from substrate.agents.tools.tool import (
    TOOL_NAME_READ_FILE,
    TOOL_NAME_WRITE_FILE,
    Tool,
    ToolContext,
    resolve_path,
)
from substrate.agents.tools.tool_arguments import (
    ARGUMENT_ERROR_KEY,
    decode_arguments,
    required_parameters,
)
from substrate.kernel.encoding import canonical_bytes
from substrate.kernel.errors import describe_error
from substrate.kernel.run_result import CURRENT_RUNTIME, current_record_root

_MAX_RESULT_BYTES = 48_000  # cap a tool output under the 64 KiB blob-offload threshold


def emit_tool_progress(
    *,
    call_id: str,
    tool: str,
    step: int,
    chunk: str,
    offset: int,
    eof: bool = False,
) -> None:
    """From inside a tool body (running in `asyncio.to_thread`), post a `ToolProgress` envelope to
    the current runtime's inbox. Outside a runtime (a direct unit-test call to `entry.run`) this is
    a silent no-op and the tool's output still returns normally. Cross-thread safe: the post goes
    through `loop.call_soon_threadsafe(runtime.inject_event, ...)`."""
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
    """The `ToolContext` for one tool call. `report_progress` posts a chunk attributed to this call
    (the caller owns the offset and the eof flag); `on_cancel` appends to the call's own
    `cancel_hooks` list, which the runner runs when the call is cancelled."""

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
    """An output past `_MAX_RESULT_BYTES` kept inline, under the blob-offload threshold: an
    offloaded payload loses the loop-control fields (step) and hands the model a blob ref instead
    of the output, which wedges the loop. `read_file` has a continuation call, so it is truncated
    to what fits with the pagination marker it emits when its own line window stops short of the
    end; every other tool gets a notice to narrow the request. A line costs the bytes its JSON
    string takes on the record: the two for its quotes stand for the escaped newline."""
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
    """The file a `write_file` call lands on: its path resolved against the tool's workspace, so
    `a/main.py` and `b/main.py` differ and two spellings of one file agree. Lexical, so a path the
    filesystem would refuse still compares and the write itself reports the error."""
    return Path(os.path.abspath(resolve_path(entry.workspace or Path(), path_argument)))


def tool_runner(tools: dict[str, Tool]) -> Callable[[], Any]:
    """A zero-argument factory for the loop's `tool` Producer: each call returns a fresh body whose
    `previous_write` marker lives for one run (the Producer's `state=` form).

    Anti-spin guard (arena finding, 2026-07-02): a strong model, told in-prompt not to, re-wrote
    the same file 16 times in a row without running it. A second consecutive `write_file` to the
    same file, with no run or read between, becomes a ToolResult with ok=False that tells the model
    to verify first. A prompt is a request; the loop can enforce."""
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
            # The body runs in a worker thread so a blocking tool (a subprocess, a filesystem walk)
            # does not pin the loop and block an interrupt. Cancelling this await does not stop the
            # thread; the tool registered what does (kill its process group), and the thread then
            # returns on its own.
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
            # a non-encodable output fails here as a ToolResult, not at emit time in the runtime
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
