# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Defines a tool, the context of one call and the names of the library's tools."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import Any, Final, NamedTuple, Protocol

from msgspec import Struct

from substrate_tools.exceptions import ToolCancelled as ToolCancelled
from substrate_tools.utils import (
    as_boolean as as_boolean,
    positive_integer as positive_integer,
    require_argument as require_argument,
    resolve_path as resolve_path,
)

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
