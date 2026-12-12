# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey

from __future__ import annotations

from collections.abc import Callable
from typing import Any, NamedTuple, Protocol

from msgspec import Struct


class _ProgressReporter(Protocol):
    def __call__(self, chunk: str, *, offset: int, eof: bool) -> None: ...


class ToolContext(Struct, frozen=True):
    """What the producer hands a tool body for ONE call, as its optional second argument. Build-time
    only: it carries callables and the live runtime, and is never emitted onto a record.
    `report_progress` posts one progress chunk attributed to this call; `on_cancel` registers a stop
    for what the body started, run when the call is cancelled."""

    runtime: Any
    record_root: str | None
    call_id: str
    report_progress: _ProgressReporter
    on_cancel: Callable[[Callable[[], None]], None]


class Tool(NamedTuple):
    name: str
    describe: str  # one line for the model's prompt — its available tool surface
    deterministic: bool
    # run(args, ctx=None) -> a structured result; raise on failure. `args` is the recorded
    # positional list for a tool whose `args_type` is None, and the decoded `args_type` Struct
    # otherwise (see `decode_args`).
    run: Callable[[Any, ToolContext | None], Any]
    # Optional JSON-schema for the tool's parameters. A tool authored OUTSIDE tools.py (the
    # documented extension seam — a caller-composed suite) carries its schema HERE, and the schema
    # helpers in `substrate/tools/tools.py` fall back to it when the tool has no `args_type`, or is
    # `x-args-passthrough`.
    # Without this a third tool is invisible to native tool-calling (dropped by ollama_tools, args
    # unmappable) with no error — the  delegate bug, fixed at the CLASS level this time
    # (Addendum D4).
    schema: dict[str, Any] | None = None
    # a migrated tool names its typed args Struct here. The recorded `ToolCall.args` stays
    # the positional list; `decode_args` builds this Struct from that list, by field order, as the
    # body's input. None = unmigrated: the body still takes the list.
    args_type: type[Struct] | None = None


class ToolCancelled(Exception):
    """The user's interrupt reached a walking tool (glob, grep) between two directories."""
