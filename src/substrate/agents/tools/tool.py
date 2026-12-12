# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey

from __future__ import annotations

from collections.abc import Callable
from typing import Any, NamedTuple, Protocol

from msgspec import UNSET, Struct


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


def positive_int(value: Any, name: str, default: int) -> int:
    """A count argument a model supplied (`limit`, `offset`): absent means `default`; anything
    below 1 is an error the model can read and correct (errors-as-observations). Silently
    honoring `limit: 0` returned an empty result as a success; a real model sent exactly
    that to list_records on 2026-10-01 (real-model tier)."""
    if value is None:
        return default
    try:
        n = int(value)
    except (TypeError, ValueError):
        raise ValueError(
            f"{name} must be a whole number >= 1 (got {value!r}); omit it for {default}"
        ) from None
    if n < 1:
        raise ValueError(f"{name} must be >= 1 (got {n}); omit it for {default}")
    return n


def require_argument(value: Any, key: str, tool_name: str) -> Any:
    """Return `value` or raise ValueError naming the tool + the missing key (`value` is `UNSET` when
    the model sent no such key). The tool_loop layer catches ValueError and wraps it as
    `ToolResult(ok=False, error=<msg>)`; a typed message is what the model reads on the wire. A bare
    KeyError would surface as `error="'k'"` — cryptic, no tool context."""
    if value is UNSET:
        raise ValueError(f"{tool_name}: missing required argument {key!r}")
    return value
