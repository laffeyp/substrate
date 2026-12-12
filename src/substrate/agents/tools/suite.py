# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey

from __future__ import annotations

from functools import partial
from pathlib import Path

from substrate.agents.tools.background_tasks import TaskTable
from substrate.agents.tools.file_tools import (
    EditFile,
    Glob,
    Grep,
    ListDir,
    ReadFile,
    WriteFile,
    edit_file,
    glob,
    grep,
    list_dir,
    read_file,
    write_file,
)
from substrate.agents.tools.image_tools import FetchUrlImage, ReadImage, fetch_url_image, read_image
from substrate.agents.tools.shell_tool import (
    Bash,
    BashOutput,
    BashStop,
    BashTasks,
    bash,
    bash_output,
    bash_stop,
    bash_tasks,
)
from substrate.agents.tools.tool import (
    TOOL_NAME_BASH,
    TOOL_NAME_BASH_OUTPUT,
    TOOL_NAME_BASH_STOP,
    TOOL_NAME_BASH_TASKS,
    TOOL_NAME_EDIT_FILE,
    TOOL_NAME_FETCH_URL_IMAGE,
    TOOL_NAME_GLOB,
    TOOL_NAME_GREP,
    TOOL_NAME_LIST_DIRECTORY,
    TOOL_NAME_READ_FILE,
    TOOL_NAME_READ_IMAGE,
    TOOL_NAME_WEB_FETCH,
    TOOL_NAME_WRITE_FILE,
    Tool,
)
from substrate.agents.tools.web_tools import WebFetch, web_fetch


def file_and_shell_suite(
    root: Path,
    *,
    owner: str,
    tasks: TaskTable,
    environment_exclusions: frozenset[str],
) -> dict[str, Tool]:
    """The file, image, web and shell tools rooted at a WORKSPACE directory. Relative paths and
    `bash` resolve against `root`; absolute paths still go where named.

    `owner` names who the bash tool's background tasks belong to; `tasks` is the table those tasks
    live in, so the tools that start a task and whatever ends it hold the same one.
    `environment_exclusions` names the environment variables a `bash` command does not inherit."""
    return {
        TOOL_NAME_READ_FILE: Tool(
            TOOL_NAME_READ_FILE,
            "read_file(path, offset=1, limit) -> line-numbered text ('<n>\\t<line>'); offset is a 1-based line. Output is capped at ~48 KB inline; if the file is larger, the tail is a marker '… <N> more line(s); read_file(path, <next>) for the rest' — call it with that <next> offset to page.",
            False,
            partial(read_file, root),
            args_type=ReadFile,
        ),
        TOOL_NAME_READ_IMAGE: Tool(
            TOOL_NAME_READ_IMAGE,
            'read_image(path) -> {"$blob": ..., "bytes": n, "width": w, "height": h}',
            False,
            partial(read_image, root),
            args_type=ReadImage,
        ),
        TOOL_NAME_FETCH_URL_IMAGE: Tool(
            TOOL_NAME_FETCH_URL_IMAGE,
            'fetch_url_image(url) -> {"$blob": ..., "bytes": n, "width": w, "height": h}',
            False,
            partial(fetch_url_image, root),
            args_type=FetchUrlImage,
        ),
        TOOL_NAME_LIST_DIRECTORY: Tool(
            TOOL_NAME_LIST_DIRECTORY,
            "list_dir(path) -> directory entries",
            False,
            partial(list_dir, root),
            args_type=ListDir,
        ),
        TOOL_NAME_GLOB: Tool(
            TOOL_NAME_GLOB,
            "glob(pattern, root='.') -> file paths matching a glob like '**/*.py' (sorted)",
            False,
            partial(glob, root),
            args_type=Glob,
        ),
        TOOL_NAME_GREP: Tool(
            TOOL_NAME_GREP,
            "grep(regex, path='.') -> matching 'file:line: text' (a real regex, not a substring)",
            False,
            partial(grep, root),
            args_type=Grep,
        ),
        TOOL_NAME_WEB_FETCH: Tool(
            TOOL_NAME_WEB_FETCH,
            "web_fetch(url) -> the page text",
            False,
            web_fetch,
            args_type=WebFetch,
        ),
        TOOL_NAME_EDIT_FILE: Tool(
            TOOL_NAME_EDIT_FILE,
            "edit_file(path, search, replace, replace_all=false) -> surgical search/replace; `search` "
            "must match the file's exact bytes EXACTLY ONE place or it errors (add context to "
            "disambiguate, or pass replace_all=true to change every occurrence, e.g. a rename). Match "
            "file content only — do NOT include read_file's leading '<n>\\t' line-number prefix; keep "
            "`search` minimal (1-3 lines, just enough to be unique) (SIDE EFFECT)",
            False,
            partial(edit_file, root),
            args_type=EditFile,
        ),
        TOOL_NAME_WRITE_FILE: Tool(
            TOOL_NAME_WRITE_FILE,
            "write_file(path, text) -> create/overwrite a file (SIDE EFFECT)",
            False,
            partial(write_file, root),
            args_type=WriteFile,
            workspace=root,
        ),
        TOOL_NAME_BASH: Tool(
            TOOL_NAME_BASH,
            "bash(cmd, timeout_s?=120 max 600, run_in_background?=false) -> {exit, stdout, stderr}; "
            "a command still running at timeout_s moves to the background (task_id); "
            "run_in_background=true returns a task_id at once — use it for servers, watchers and "
            "long builds (SIDE EFFECT)",
            False,
            partial(bash, root, owner, tasks, environment_exclusions=environment_exclusions),
            args_type=Bash,
        ),
        TOOL_NAME_BASH_OUTPUT: Tool(
            TOOL_NAME_BASH_OUTPUT,
            "bash_output(task_id, offset?=0, err_offset?=0) -> a background task's status (running | "
            "exited | stopped), exit code, and output after those byte offsets; pass back next_offset",
            False,
            partial(bash_output, owner, tasks),
            args_type=BashOutput,
        ),
        TOOL_NAME_BASH_STOP: Tool(
            TOOL_NAME_BASH_STOP,
            "bash_stop(task_id) -> stop a background task and every process it started (SIDE EFFECT)",
            False,
            partial(bash_stop, owner, tasks),
            args_type=BashStop,
        ),
        TOOL_NAME_BASH_TASKS: Tool(
            TOOL_NAME_BASH_TASKS,
            "bash_tasks() -> the background tasks bash has started: command, status, runtime",
            False,
            partial(bash_tasks, owner, tasks),
            args_type=BashTasks,
        ),
    }
