# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Defines a tool, the context of one call and the names of the library's tools."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import Any, Final, NamedTuple, Protocol

from msgspec import UNSET, Struct

from substrate.tools.exceptions import ToolCancelled as ToolCancelled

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
    runtime: Any
    record_root: str | None
    call_id: str
    report_progress: _ProgressReporter
    on_cancel: Callable[[Callable[[], None]], None]


class Tool(NamedTuple):
    name: str
    describe: str
    deterministic: bool
    run: Callable[[Any, ToolContext | None], Any]
    schema: dict[str, Any] | None = None
    args_type: type[Struct] | None = None
    workspace: Path | None = None


def positive_integer(value: Any, name: str, default: int) -> int:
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
    if isinstance(v, str):
        return v.strip().lower() not in ("", "false", "0", "no", "off")
    return bool(v)


def resolve_path(root: Path, p: Any) -> Path:
    return root / Path(str(p))


def require_argument(value: Any, key: str, tool_name: str) -> Any:
    if value is UNSET:
        raise ValueError(f"{tool_name}: missing required argument {key!r}")
    return value
