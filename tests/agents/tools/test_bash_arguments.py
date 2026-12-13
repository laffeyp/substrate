# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Sprint 433: edit_file, write_file, bash, bash_output, bash_stop, bash_tasks, web_fetch, add and
mul read typed args Structs decoded from the UNCHANGED recorded positional list. For each, the
tables pin what the pre-seam list body produced: the recorded ToolCall.args, the ToolResult payload,
the error type and text; and arguments_schema(Struct) equals the tool's pre-437 schema literal entry
(tests/fixtures/tool_schemas_437.json). Bodies that write or start tasks run against a fresh fixture
per call and pin the resulting file tree as well as the return value."""

from __future__ import annotations

import re
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any, Final

import msgspec
import pytest
from substrate.agents.testing.tool_arguments import positional
from tests.support.tool_bytes import at_root, mask_root, observe

from substrate.agents.tools.shell_tool import Bash, bash
from substrate.agents.tools.suite import file_and_shell_suite
from substrate.tools import SUBSTRATE_LAUNCH_VARS

from tests.support.tool_argument_suite import OWNER, TASKS, file_and_shell_tools
from tests.support.tool_argument_tables import pair, table_rows


TASKS_OWNER: Final[str] = "test:tool_args_433:tasks"  # bash_tasks lists a whole owner
_VOLATILE: Final[frozenset[str]] = frozenset(
    {"task_id", "pid", "stdout_file", "stderr_file", "background_task_id", "runtime_s"}
)


@pytest.fixture(autouse=True)
def _stop_tasks() -> Any:
    yield
    TASKS.stop_owner(OWNER, "test teardown")
    TASKS.stop_owner(TASKS_OWNER, "test teardown")


def _norm(value: Any) -> Any:
    """A task's id, pid, files and runtime differ between any two runs; every other key is
    compared."""
    if isinstance(value, str):
        return re.sub(r"bg_[0-9a-f]{8}", "bg_<n>", value)  # the id also appears in the stderr notes
    if isinstance(value, dict):
        return {k: ("<n>" if k in _VOLATILE else _norm(v)) for k, v in value.items()}
    if isinstance(value, list):
        return [_norm(v) for v in value]
    return value


_NOT_FOUND = re.compile(r"^(/bin/sh): (?:\d+: )?(\S+): (?:command )?not found$", re.MULTILINE)


def _one_shell(result: Any) -> Any:
    if isinstance(result, dict) and isinstance(result.get("stderr"), str):
        return {**result, "stderr": _NOT_FOUND.sub(r"\1: \2: not found", result["stderr"])}
    return result


def _fresh_task(ws: Path, owner: str = OWNER) -> str:
    """A background task that has printed `hello` and is still running."""
    r = bash(
        ws, owner, TASKS, positional(Bash, ["echo hello; sleep 30", None, True])
    )  # the migrated body, only to start a task
    task = TASKS.get(owner, r["task_id"])
    end = time.monotonic() + 5
    while time.monotonic() < end and task.stdout_file.stat().st_size == 0:
        time.sleep(0.02)
    return str(r["task_id"])


_BASH_CASES = table_rows("rest_of_suite", "bash_cases", result=pair)


@pytest.mark.parametrize(
    ("label", "named", "args", "result"), _BASH_CASES, ids=[c[0] for c in _BASH_CASES]
)
def test_bash_pinned(
    tmp_path: Path, label: str, named: dict[str, Any], args: list[Any], result: Any
) -> None:
    ws = tmp_path / "ws"
    ws.mkdir()
    base = file_and_shell_suite(
        ws, owner=OWNER, tasks=TASKS, environment_exclusions=SUBSTRATE_LAUNCH_VARS
    )["bash"]
    suite = file_and_shell_tools(ws, wrap={"bash": lambda s: _one_shell(_norm(base.run(s)))})
    assert mask_root(observe(suite, "bash", at_root(named, ws)), ws) == (args, result)


def test_bash_runs_in_the_workspace(tmp_path: Path) -> None:
    ws = tmp_path / "ws"
    ws.mkdir()
    observe(file_and_shell_tools(ws), "bash", {"cmd": "touch flag"})
    assert (ws / "flag").exists()


def _with_task(
    ws: Path, call: Callable[[Any], Any], put: Callable[[Any, str], Any]
) -> Callable[[Any], Any]:
    """Each call gets its own running task; the placeholder id `TID` becomes that task's id."""

    def run(a: Any) -> Any:
        tid = _fresh_task(ws)
        try:
            return _norm(call(put(a, tid)))
        finally:
            TASKS.stop_owner(OWNER, "case over")

    return run


def _put_struct(a: Any, tid: str) -> Any:
    return msgspec.structs.replace(a, task_id=tid) if a.task_id == "TID" else a


_BASH_OUTPUT_CASES = table_rows("rest_of_suite", "bash_output_cases", result=pair)


@pytest.mark.parametrize(
    ("label", "named", "args", "result"),
    _BASH_OUTPUT_CASES,
    ids=[c[0] for c in _BASH_OUTPUT_CASES],
)
def test_bash_output_pinned(
    tmp_path: Path, label: str, named: dict[str, Any], args: list[Any], result: Any
) -> None:
    ws = tmp_path / "ws"
    ws.mkdir()
    new_tool = file_and_shell_suite(
        ws, owner=OWNER, tasks=TASKS, environment_exclusions=SUBSTRATE_LAUNCH_VARS
    )["bash_output"]
    suite = file_and_shell_tools(
        ws, wrap={"bash_output": _with_task(ws, new_tool.run, _put_struct)}
    )
    assert mask_root(observe(suite, "bash_output", at_root(named, ws)), ws) == (args, result)


_BASH_STOP_CASES = table_rows("rest_of_suite", "bash_stop_cases", result=pair)


@pytest.mark.parametrize(
    ("label", "named", "args", "result"), _BASH_STOP_CASES, ids=[c[0] for c in _BASH_STOP_CASES]
)
def test_bash_stop_pinned(
    tmp_path: Path, label: str, named: dict[str, Any], args: list[Any], result: Any
) -> None:
    ws = tmp_path / "ws"
    ws.mkdir()
    new_tool = file_and_shell_suite(
        ws, owner=OWNER, tasks=TASKS, environment_exclusions=SUBSTRATE_LAUNCH_VARS
    )["bash_stop"]
    suite = file_and_shell_tools(ws, wrap={"bash_stop": _with_task(ws, new_tool.run, _put_struct)})
    assert mask_root(observe(suite, "bash_stop", at_root(named, ws)), ws) == (args, result)


_BASH_TASKS_CASES = table_rows("rest_of_suite", "bash_tasks_cases", result=pair)


@pytest.mark.parametrize(
    ("label", "named", "args", "started", "result"),
    _BASH_TASKS_CASES,
    ids=[c[0] for c in _BASH_TASKS_CASES],
)
def test_bash_tasks_pinned(
    tmp_path: Path, label: str, named: dict[str, Any], args: list[Any], started: int, result: Any
) -> None:
    ws = tmp_path / "ws"
    ws.mkdir()
    owner = f"{TASKS_OWNER}:{tmp_path.name}"
    base = file_and_shell_suite(
        ws, owner=owner, tasks=TASKS, environment_exclusions=SUBSTRATE_LAUNCH_VARS
    )["bash_tasks"]
    suite = file_and_shell_tools(ws, wrap={"bash_tasks": lambda s: _norm(base.run(s))})
    try:
        for _ in range(started):
            _fresh_task(ws, owner)
        assert observe(suite, "bash_tasks", named) == (args, result)
        assert len(TASKS.tasks_of(owner)) == started
    finally:
        TASKS.stop_owner(owner, "case over")
