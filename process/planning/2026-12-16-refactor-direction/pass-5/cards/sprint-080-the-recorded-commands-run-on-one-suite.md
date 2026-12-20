---
id: 080
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 080 — the recorded commands run on the suite they test

## scope

`tests/substrate_tools/test_bash_arguments.py` runs each recorded call on the shared suite, with the task it needs started before the call, and compares the answer with its changing values left out. It holds no `Any` by itself.

## prerequisites

- 066 (the module under test)
- 076 (`TABLE_FOLDER`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/substrate_tools/test_bash_arguments.py`
- `tests/support/tool_argument_suite.py`, as card 076 leaves it
- `src/substrate/testing_support/tool_arguments.py`, `observe`
- `src/substrate/testing_support/background_task_start.py`
- `tests/fixtures/tool_args/rest_of_suite.json`, the four `bash` tables

## signal contract

### Emits

- none; tests only

### Consumes

- the files under `context_files`

### Invariants

- Every recorded case is still run, and every assertion stays.
- The fixture files do not change.

## artifact contract

### Files created

- none

### Files modified

- `tests/substrate_tools/test_bash_arguments.py`

### Edits

The whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the recorded arguments and results of bash, bash_output, bash_stop and bash_tasks."""

from __future__ import annotations

import re
import time
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest

from substrate.testing_support.background_task_start import start_background_task
from substrate.testing_support.tool_argument_tables import pair, table_rows
from substrate.testing_support.tool_arguments import at_root, mask_root, observe
from substrate_tools.background_tasks import TaskTable
from substrate_tools.suite import file_and_shell_suite
from substrate_tools.tool import Tool
from tests.support.tool_argument_suite import OWNER, TABLE_FOLDER, TASKS, file_and_shell_tools

_CHANGING = frozenset(
    {"task_id", "pid", "stdout_file", "stderr_file", "background_task_id", "runtime_s"}
)
_NOT_FOUND = re.compile(r"^(/bin/sh): (?:\d+: )?(\S+): (?:command )?not found$", re.MULTILINE)
_PLACEHOLDER = "TID"


@pytest.fixture
def workspace(tmp_path: Path) -> Iterator[Path]:
    workspace = tmp_path / "ws"
    workspace.mkdir()
    yield workspace
    TASKS.stop_owner(OWNER, "test teardown")


def _settled(value: object) -> object:
    if isinstance(value, str):
        return _NOT_FOUND.sub(r"\1: \2: not found", re.sub(r"bg_[0-9a-f]{8}", "bg_<n>", value))
    if isinstance(value, dict):
        return {key: "<n>" if key in _CHANGING else _settled(v) for key, v in value.items()}
    if isinstance(value, list):
        return [_settled(item) for item in value]
    return value


def _observed(workspace: Path, name: str, named: dict[str, Any]) -> tuple[list[Any], object]:
    suite = file_and_shell_tools(workspace)
    args, result = observe(suite, name, at_root(named, workspace))
    if result is not None and result[0] == "ok":
        result = ("ok", _settled(result[1]))
    return mask_root((args, result), workspace)


def _start_a_task_that_has_spoken(suite: dict[str, Tool]) -> str:
    task_id = start_background_task(suite, "echo hello; sleep 30")
    output = TASKS.get(OWNER, task_id).stdout_file
    deadline = time.monotonic() + 5
    while time.monotonic() < deadline and output.stat().st_size == 0:
        time.sleep(0.02)
    return task_id


def _rows(key: str) -> list[tuple[Any, ...]]:
    return table_rows(TABLE_FOLDER, "rest_of_suite", key, result=pair)


_BASH_CASES = _rows("bash_cases")


@pytest.mark.parametrize(
    ("label", "named", "args", "result"), _BASH_CASES, ids=[case[0] for case in _BASH_CASES]
)
def test_a_command_gives_its_recorded_answer(
    workspace: Path, label: str, named: dict[str, Any], args: list[Any], result: object
) -> None:
    assert _observed(workspace, "bash", named) == (args, result)


def test_a_command_runs_in_the_workspace(workspace: Path) -> None:
    observe(file_and_shell_tools(workspace), "bash", {"cmd": "touch flag"})

    assert (workspace / "flag").exists()


_TASK_CASES = [
    pytest.param(name, named, args, result, id=f"{name} {label}")
    for name in ("bash_output", "bash_stop")
    for label, named, args, result in _rows(f"{name}_cases")
]


@pytest.mark.parametrize(("name", "named", "args", "result"), _TASK_CASES)
def test_a_task_is_read_and_stopped_as_recorded(
    workspace: Path, name: str, named: dict[str, Any], args: list[Any], result: object
) -> None:
    task_id = _start_a_task_that_has_spoken(file_and_shell_tools(workspace))
    if named.get("task_id") == _PLACEHOLDER:
        named = {**named, "task_id": task_id}

    recorded, observed = _observed(workspace, name, named)

    assert [_PLACEHOLDER if arg == task_id else arg for arg in recorded] == args
    assert observed == result


_BASH_TASKS_CASES = _rows("bash_tasks_cases")


@pytest.mark.parametrize(
    ("label", "named", "args", "started", "result"),
    _BASH_TASKS_CASES,
    ids=[case[0] for case in _BASH_TASKS_CASES],
)
def test_the_tasks_of_an_owner_are_listed_as_recorded(
    tmp_path: Path, label: str, named: dict[str, Any], args: list[Any], started: int, result: object
) -> None:
    tasks = TaskTable(tmp_path / "bash")
    suite = file_and_shell_suite(
        tmp_path, owner=OWNER, tasks=tasks, environment_exclusions=frozenset()
    )
    for _ in range(started):
        start_background_task(suite, "echo hello; sleep 30")
    try:
        recorded, observed = observe(suite, "bash_tasks", named)
    finally:
        stopped = tasks.stop_all("test teardown")

    assert observed is not None
    assert (recorded, (observed[0], _settled(observed[1]))) == (args, result)
    assert stopped == started
```

### Content assertions

- `sh -c '! grep -nE "_with_task|_put_struct|autouse" tests/substrate_tools/test_bash_arguments.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/substrate_tools/test_bash_arguments.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,E722,BLE001,S110,B904,PT011 tests/substrate_tools/test_bash_arguments.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/substrate_tools/test_bash_arguments.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/substrate_tools/test_bash_arguments.py` returns 0

## observation contract

None; the tests are the check. They run real commands.

## rules

- 12: `start_background_task` starts the task, and the shared suite runs the calls. The tables of `bash_output` and `bash_stop` are read by one test.
- 14: the task is started before the call, where four nested functions started it inside the tool.
- 21: the tool that is tested is the library's own, and not a wrapper around it.

## done criteria

No test replaces a tool's `run`.

## notes

The list of tasks is read on a table of its own, so it holds the tasks of that test alone; the shared table keeps an ended task, and an owner with a name made from the test's folder stood for that before.

The recorded arguments hold `TID` where a call named the task, so the test puts it back before it compares.

A shell says a missing command in two ways, with and without a line number; `_NOT_FOUND` makes one of them, as before.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
