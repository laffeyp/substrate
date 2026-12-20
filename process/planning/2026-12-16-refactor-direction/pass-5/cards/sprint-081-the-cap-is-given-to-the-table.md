---
id: 081
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 081 — the tests of background commands use what a caller uses

## scope

`tests/substrate_tools/test_background_commands.py` gives the output cap to a `TaskTable` of its own, in place of writing to the table's private `_cap`. Each test has a table, two small helpers read and wait, and the names say the behavior without a number.

## prerequisites

- 065, 066 (the modules under test)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/substrate_tools/test_background_commands.py`
- `src/substrate_tools/background_tasks.py`, as card 065 leaves it
- `src/substrate_tools/shell_tool.py`, as card 066 leaves it

## signal contract

### Emits

- none; tests only

### Consumes

- the files under `context_files`

### Invariants

- Every assertion of the seven tests stays, with its original timing limit.

## artifact contract

### Files created

- none

### Files modified

- `tests/substrate_tools/test_background_commands.py`

### Edits

The whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the background commands of the bash tool: start, read, stop, output cap and ownership."""

from __future__ import annotations

import os
import time
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import Any

import pytest

from substrate_tools.background_tasks import TaskTable
from substrate_tools.shell_tool import (
    Bash,
    BashOutput,
    BashStop,
    BashTasks,
    bash,
    bash_output,
    bash_stop,
    bash_tasks,
)

OWNER = "test"
SMALL_CAP_BYTES = 20_000
WRITES_WITHOUT_END = (
    'python3 -c "import sys,time\n'
    "while True:\n"
    " sys.stdout.write('x'*1000); sys.stdout.flush(); time.sleep(0.005)\""
)


@pytest.fixture
def tasks(tmp_path: Path) -> Iterator[TaskTable]:
    table = TaskTable(tmp_path / "bash", output_cap_bytes=SMALL_CAP_BYTES)
    yield table
    table.stop_all("test teardown")


def _is_alive(pid: int) -> bool:
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    return True


def _becomes_true(condition: Callable[[], bool], seconds: float = 10.0) -> bool:
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        if condition():
            return True
        time.sleep(0.05)
    return condition()


def _read(tasks: TaskTable, task_id: str, offset: int = 0) -> dict[str, Any]:
    return bash_output(OWNER, tasks, BashOutput(task_id, offset))


def _ends(tasks: TaskTable, task_id: str, status: str, seconds: float = 10.0) -> bool:
    return _becomes_true(lambda: _read(tasks, task_id)["status"] == status, seconds)


def _start(root: Path, tasks: TaskTable, command: str) -> str:
    return str(bash(root, OWNER, tasks, Bash(command, run_in_background=True))["task_id"])


def test_a_background_command_returns_at_once(tmp_path: Path, tasks: TaskTable) -> None:
    started = time.monotonic()

    answer = bash(tmp_path, OWNER, tasks, Bash("sleep 1; echo built", run_in_background=True))

    assert time.monotonic() - started < 2
    assert answer["status"] == "running"
    assert answer["task_id"].startswith("bg_")


def test_the_output_of_a_background_command_is_read_once_it_ended(
    tmp_path: Path, tasks: TaskTable
) -> None:
    task_id = _start(tmp_path, tasks, "echo built")

    assert _ends(tasks, task_id, "exited")
    output = _read(tasks, task_id)
    assert output["exit"] == 0
    assert output["stdout"] == "built\n"


def test_a_read_from_the_next_offset_gives_only_new_output(
    tmp_path: Path, tasks: TaskTable
) -> None:
    task_id = _start(tmp_path, tasks, "echo built")
    assert _ends(tasks, task_id, "exited")

    following = _read(tasks, task_id, _read(tasks, task_id)["next_offset"])

    assert following["stdout"] == ""


def test_a_sleep_is_killed_at_its_time_limit(tmp_path: Path, tasks: TaskTable) -> None:
    killed = bash(tmp_path, OWNER, tasks, Bash("sleep 5; echo never", timeout_s=1))

    assert killed["timed_out"] is True
    assert "never" not in killed["stdout"]


def test_another_command_goes_on_in_the_background_at_its_time_limit(
    tmp_path: Path, tasks: TaskTable
) -> None:
    command = "python3 -c \"import time; time.sleep(3); print('done')\""

    moved = bash(tmp_path, OWNER, tasks, Bash(command, timeout_s=1))

    assert moved["moved_to_background"] is True
    assert moved["exit"] is None
    assert _ends(tasks, moved["task_id"], "exited", 15)
    assert _read(tasks, moved["task_id"])["stdout"] == "done\n"


def test_a_stop_kills_the_group_and_a_descendant_that_left_it(
    tmp_path: Path, tasks: TaskTable
) -> None:
    pid_file = tmp_path / "setsid.pid"
    task_id = _start(
        tmp_path,
        tasks,
        f'python3 -c "import os,time; os.setsid(); time.sleep(60)" & echo $! > {pid_file}; '
        "sleep 60",
    )
    assert _becomes_true(lambda: pid_file.exists() and pid_file.read_text().strip() != "")
    escaped = int(pid_file.read_text())
    assert _becomes_true(lambda: os.getpgid(escaped) == escaped)

    stopped = bash_stop(OWNER, tasks, BashStop(task_id))

    assert stopped["status"] == "stopped"
    assert _becomes_true(lambda: not _is_alive(escaped), 5)


def test_a_child_the_shell_leaves_behind_ends_with_its_owner(
    tmp_path: Path, tasks: TaskTable
) -> None:
    pid_file = tmp_path / "child.pid"
    started = time.monotonic()

    answer = bash(tmp_path, OWNER, tasks, Bash(f"sleep 30 & echo $! > {pid_file}; echo hi"))

    assert time.monotonic() - started < 3, "a backgrounded child held the call open"
    assert (answer["exit"], answer["stdout"]) == (0, "hi\n")
    assert _read(tasks, answer["background_task_id"])["status"] == "running"
    child = int(pid_file.read_text())
    assert tasks.stop_owner(OWNER, "session ended") == 1
    assert _becomes_true(lambda: not _is_alive(child), 5)


def test_a_command_that_writes_past_the_cap_is_stopped_and_says_so(
    tmp_path: Path, tasks: TaskTable
) -> None:
    task_id = _start(tmp_path, tasks, WRITES_WITHOUT_END)

    assert _ends(tasks, task_id, "stopped")
    reason = f"output passed {SMALL_CAP_BYTES} bytes"
    assert reason in _read(tasks, task_id)["stopped_because"]
    assert reason in tasks.get(OWNER, task_id).stderr_file.read_text()


def test_no_ended_task_is_listed_as_running(tmp_path: Path, tasks: TaskTable) -> None:
    done = _start(tmp_path, tasks, "true")
    stopped = _start(tmp_path, tasks, "sleep 30")

    bash_stop(OWNER, tasks, BashStop(stopped))

    assert _ends(tasks, done, "exited")
    assert _read(tasks, stopped)["status"] == "stopped"
    listed = {task["task_id"]: task["status"] for task in bash_tasks(OWNER, tasks, BashTasks())}
    assert listed == {done: "exited", stopped: "stopped"}


def test_another_owner_cannot_see_or_stop_a_task(tmp_path: Path, tasks: TaskTable) -> None:
    task_id = _start(tmp_path, tasks, "sleep 30")

    with pytest.raises(KeyError, match="no background task"):
        bash_stop("someone-else", tasks, BashStop(task_id))
    assert bash_tasks("someone-else", tasks, BashTasks()) == []
```

### Content assertions

- `sh -c '! grep -nE "_cap\b|monkeypatch|def test_[0-9]" tests/substrate_tools/test_background_commands.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/substrate_tools/test_background_commands.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,E722,BLE001,S110,B904,PT011 tests/substrate_tools/test_background_commands.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/substrate_tools/test_background_commands.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/substrate_tools/test_background_commands.py` returns 0

## observation contract

None; the tests are the check. They run real commands and look at real processes.

## rules

- 15: the cap is an argument of the constructor, and the test uses it.
- 21: no test reaches into the table, and each checks one behavior.

## done criteria

Ten tests stand for the seven, and none shares a table with another.

## notes

Build correction (E5, 2026-12-20): the source has seven tests. Splitting its first test into three and its second into two yields ten. The rewrite keeps the source's two-second return limit, ten-second default waits, fifteen-second wait for the command moved to the background, one-second foreground timeouts and three-second command fixture. The earlier card misstated the counts and changed those timings.

`test_1_…` is the first three tests, and `test_2_…` the two after them. The others keep their order.

The escape test waits until the child has a group of its own. It waited until the child was alive, which could come before it had left the group.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
