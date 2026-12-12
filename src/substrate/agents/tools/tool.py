# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import Any, Final, NamedTuple, Protocol

from msgspec import UNSET, Struct

TOOL_NAME_READ_FILE: Final[str] = "read_file"
TOOL_NAME_READ_IMAGE: Final[str] = "read_image"
TOOL_NAME_FETCH_URL_IMAGE: Final[str] = "fetch_url_image"
TOOL_NAME_LIST_DIRECTORY: Final[str] = "list_dir"
TOOL_NAME_GLOB: Final[str] = "glob"
TOOL_NAME_GREP: Final[str] = "grep"
TOOL_NAME_WEB_FETCH: Final[str] = "web_fetch"
TOOL_NAME_EDIT_FILE: Final[str] = "edit_file"
TOOL_NAME_WRITE_FILE: Final[str] = "write_file"
TOOL_NAME_BASH: Final[str] = "bash"
TOOL_NAME_BASH_OUTPUT: Final[str] = "bash_output"
TOOL_NAME_BASH_STOP: Final[str] = "bash_stop"
TOOL_NAME_BASH_TASKS: Final[str] = "bash_tasks"
TOOL_NAME_INSPECT_RECORD: Final[str] = "inspect_record"

LIBRARY_TOOL_NAMES: Final[frozenset[str]] = frozenset(
    {
        TOOL_NAME_READ_FILE,
        TOOL_NAME_READ_IMAGE,
        TOOL_NAME_FETCH_URL_IMAGE,
        TOOL_NAME_LIST_DIRECTORY,
        TOOL_NAME_GLOB,
        TOOL_NAME_GREP,
        TOOL_NAME_WEB_FETCH,
        TOOL_NAME_EDIT_FILE,
        TOOL_NAME_WRITE_FILE,
        TOOL_NAME_BASH,
        TOOL_NAME_BASH_OUTPUT,
        TOOL_NAME_BASH_STOP,
        TOOL_NAME_BASH_TASKS,
        TOOL_NAME_INSPECT_RECORD,
    }
)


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
    # otherwise (see `decode_arguments`).
    run: Callable[[Any, ToolContext | None], Any]
    # Optional JSON-schema for the tool's parameters. A tool authored OUTSIDE the library's tools
    # (the documented extension seam — a caller-composed suite) carries its schema HERE, and the
    # schema helpers in `agents/tools/tool_arguments.py` fall back to it when the tool has no
    # `args_type`, or is `x-args-passthrough`.
    # Without this a third tool is invisible to native tool-calling (dropped by ollama_tools, args
    # unmappable) with no error — the  delegate bug, fixed at the CLASS level this time
    # (Addendum D4).
    schema: dict[str, Any] | None = None
    # a migrated tool names its typed args Struct here. The recorded `ToolCall.args` stays
    # the positional list; `decode_arguments` builds this Struct from that list, by field order, as
    # the body's input. None = unmigrated: the body still takes the list.
    args_type: type[Struct] | None = None
    workspace: Path | None = None


class ToolCancelled(Exception):
    """The user's interrupt reached a walking tool (glob, grep) between two directories."""


def positive_integer(value: Any, name: str, default: int) -> int:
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


def as_boolean(v: Any) -> bool:
    """Coerce a bool tool arg the value-preserving way `int()` coerces add/mul's numbers. A small
    local model routinely STRINGIFIES scalars, and `bool("false")` is True — so a naive `bool(arg)`
    would read "false"/"0"/"no" as True and silently DISABLE edit_file's unique-or-error guard (the
    destructive mis-splice class). Treat the falsey spellings as False."""
    if isinstance(v, str):
        return v.strip().lower() not in ("", "false", "0", "no", "off")
    return bool(v)


# Every path-taking tool resolves relative paths against a per-conversation WORKSPACE root — the
# directory you start a chat in, the way Claude Code operates inside a repo. This is ERGONOMICS, not
# a jail: an ABSOLUTE path still goes exactly where the model names it (pathlib's `root / "/abs"`
# yields `/abs`), so the autonomy is unchanged — the root just gives relative paths and `bash` a
# home instead of resolving against wherever the server process happened to launch.
def resolve_path(root: Path, p: Any) -> Path:
    """A path arg resolved against the workspace root; an absolute path overrides it."""
    return root / Path(str(p))


def require_argument(value: Any, key: str, tool_name: str) -> Any:
    """Return `value` or raise ValueError naming the tool + the missing key (`value` is `UNSET` when
    the model sent no such key). The tool_loop layer catches ValueError and wraps it as
    `ToolResult(ok=False, error=<msg>)`; a typed message is what the model reads on the wire. A bare
    KeyError would surface as `error="'k'"` — cryptic, no tool context."""
    if value is UNSET:
        raise ValueError(f"{tool_name}: missing required argument {key!r}")
    return value
