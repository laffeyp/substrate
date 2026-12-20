# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Runs the tools of one run: refuses a bad call, passes on what a tool reports, caps its output."""

from __future__ import annotations

import asyncio
import os
from collections.abc import AsyncGenerator, Callable
from pathlib import Path
from typing import Any

from msgspec import Struct

from substrate.encoding import canonical_bytes
from substrate.topology.run_result import CURRENT_RUNTIME, current_record_root
from substrate.utils import describe_error
from substrate_tools.tool import TOOL_NAME_READ_FILE, TOOL_NAME_WRITE_FILE, Tool, ToolContext
from substrate_tools.tool_arguments import (
    ARGUMENT_ERROR_KEY,
    decode_arguments,
    required_parameters,
)
from substrate_tools.utils import resolve_path

_MAX_OUTPUT_BYTES = 48_000
_MARKER_BYTES = 200


class ToolOutput(Struct, frozen=True):
    chunk: str
    offset: int
    eof: bool


class ToolOutcome(Struct, frozen=True):
    output: Any
    ok: bool
    error: str


class _Write:
    def __init__(self, file: Path, path: str) -> None:
        self._file = file
        self._path = path

    @property
    def file(self) -> Path:
        return self._file

    @property
    def path(self) -> str:
        return self._path


class ToolRunner:
    def __init__(self, tools: dict[str, Tool]) -> None:
        self._tools = tools
        self._last_write: _Write | None = None

    async def run(
        self, tool: str, arguments: list[Any], call_id: str
    ) -> AsyncGenerator[ToolOutput | ToolOutcome, None]:
        last_write, self._last_write = self._last_write, None
        refusal = _refusal(tool, arguments, self._tools)
        if refusal is not None:
            yield _failed(refusal)
            return
        write = _write_of(tool, self._tools[tool], arguments)
        if write is not None and last_write is not None and write.file == last_write.file:
            self._last_write = last_write
            yield _failed(
                f"you already wrote {last_write.path} and have not run or read it — run it "
                "(bash) or read it to verify before writing it again"
            )
            return
        reports: asyncio.Queue[ToolOutput | None] = asyncio.Queue()
        cancel_hooks: list[Callable[[], None]] = []
        context = _context(call_id, reports, cancel_hooks)
        work = asyncio.create_task(
            asyncio.to_thread(_capped_output, tool, self._tools[tool], arguments, context)
        )
        work.add_done_callback(lambda _: reports.put_nowait(None))
        try:
            while (report := await reports.get()) is not None:
                yield report
        finally:
            if not work.done():
                await _cancel(work, cancel_hooks)
        outcome = await _outcome(work)
        if outcome.ok:
            self._last_write = write
        yield outcome


def _failed(error: str) -> ToolOutcome:
    return ToolOutcome(output="", ok=False, error=error)


def _refusal(tool: str, arguments: list[Any], tools: dict[str, Tool]) -> str | None:
    if tool not in tools:
        return f"unknown tool '{tool}'"
    if (
        len(arguments) == 1
        and isinstance(arguments[0], dict)
        and ARGUMENT_ERROR_KEY in arguments[0]
    ):
        return str(arguments[0][ARGUMENT_ERROR_KEY])
    missing = required_parameters(tool, tools)[len(arguments) :]
    if missing:
        return f"{tool}: missing required argument(s): {', '.join(missing)}"
    return None


def _write_of(tool: str, entry: Tool, arguments: list[Any]) -> _Write | None:
    if tool != TOOL_NAME_WRITE_FILE or not arguments:
        return None
    path = str(arguments[0])
    return _Write(Path(os.path.abspath(resolve_path(entry.workspace or Path(), path))), path)


def _context(
    call_id: str,
    reports: asyncio.Queue[ToolOutput | None],
    cancel_hooks: list[Callable[[], None]],
) -> ToolContext:
    loop = asyncio.get_running_loop()

    def report_progress(chunk: str, *, offset: int, eof: bool) -> None:
        report = ToolOutput(chunk=chunk, offset=offset, eof=eof)
        loop.call_soon_threadsafe(reports.put_nowait, report)

    record_root = current_record_root()
    return ToolContext(
        runtime=CURRENT_RUNTIME.get(),
        record_root=str(record_root) if record_root is not None else None,
        call_id=call_id,
        report_progress=report_progress,
        on_cancel=cancel_hooks.append,
    )


def _capped_output(tool: str, entry: Tool, arguments: list[Any], context: ToolContext) -> object:
    output = entry.run(decode_arguments(entry, arguments), context)
    size = len(canonical_bytes(output))
    if size <= _MAX_OUTPUT_BYTES:
        return output
    if tool == TOOL_NAME_READ_FILE and isinstance(output, str) and arguments:
        return _first_lines(output, arguments[0])
    return f"[{tool} output was {size} bytes — too large to inline; narrow the request]"


def _first_lines(numbered: str, path: object) -> str:
    lines = numbered.split("\n")
    room = _MAX_OUTPUT_BYTES - _MARKER_BYTES
    kept: list[str] = []
    for line in lines:
        room -= len(canonical_bytes(line))
        if room < 0:
            break
        kept.append(line)
    last_number = kept[-1].split("\t", 1)[0] if kept else ""
    following = int(last_number) + 1 if last_number.isdigit() else 1
    marker = (
        f"… {len(lines) - len(kept)} more line(s); "
        f"{TOOL_NAME_READ_FILE}({path!r}, {following}) for the rest"
    )
    return "\n".join([*kept, marker])


async def _outcome(work: asyncio.Task[object]) -> ToolOutcome:
    try:
        return ToolOutcome(output=await work, ok=True, error="")
    except Exception as error:  # noqa: BLE001 — whatever a tool raises is an answer for the model
        return _failed(describe_error(error))


async def _cancel(work: asyncio.Task[object], hooks: list[Callable[[], None]]) -> None:
    work.cancel()
    for hook in list(hooks):
        try:
            hook()
        except Exception:  # noqa: BLE001, S110 — a failed stop must not skip the rest
            pass
    await asyncio.gather(work, return_exceptions=True)
