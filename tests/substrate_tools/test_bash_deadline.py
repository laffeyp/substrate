# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that the deadline and cancellation of the bash tool end the command and its children."""

from __future__ import annotations

import os
import signal
import time
from collections.abc import Callable, Iterator
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from queue import Queue

import msgspec
import pytest

from substrate.testing_support.tool_arguments import cancel_ctx
from substrate_tools.background_tasks import TaskTable
from substrate_tools.shell_tool import BASH_MAX_TIMEOUT_S, Bash, bash

OWNER = "test"


@pytest.fixture
def tasks(tmp_path: Path) -> Iterator[TaskTable]:
    table = TaskTable(tmp_path / "bash")
    yield table
    table.stop_all("test teardown")


def _is_alive(pid: int) -> bool:
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    return True


def test_a_background_child_that_holds_the_pipe_does_not_hold_the_call(
    tmp_path: Path, tasks: TaskTable
) -> None:
    pid_file = tmp_path / "child.pid"
    started = time.monotonic()

    answer = bash(tmp_path, OWNER, tasks, Bash(f"sleep 30 & echo $! > {pid_file}; echo hi"))

    assert time.monotonic() - started < 5
    assert (answer["exit"], answer["stdout"]) == (0, "hi\n")
    assert answer["background_task_id"].startswith("bg_")
    assert _is_alive(int(pid_file.read_text())), "a child goes on, as in a terminal"


def test_a_deadline_kills_the_command_and_everything_it_started(
    tmp_path: Path, tasks: TaskTable
) -> None:
    pid_file = tmp_path / "child.pid"
    command = f"sleep 30 & echo $! > {pid_file}; echo started; sleep 30"
    started = time.monotonic()

    answer = bash(tmp_path, OWNER, tasks, Bash(command, timeout_s=1))

    assert time.monotonic() - started < 5
    assert answer["timed_out"] is True
    assert answer["stdout"] == "started\n", "output before the deadline comes back"
    assert "killed after 1 s" in answer["stderr"]
    time.sleep(0.2)
    assert not _is_alive(int(pid_file.read_text()))


@pytest.mark.parametrize("seconds", [0, -1, BASH_MAX_TIMEOUT_S + 1])
def test_a_time_limit_out_of_bounds_is_refused(
    tmp_path: Path, tasks: TaskTable, seconds: float
) -> None:
    with pytest.raises(ValueError, match="timeout_s must be in"):
        bash(tmp_path, OWNER, tasks, Bash("true", timeout_s=seconds))


def test_a_full_stderr_does_not_hold_the_command(tmp_path: Path, tasks: TaskTable) -> None:
    command = "python3 -c \"import sys; sys.stderr.write('x' * 200000); print('done')\""

    answer = bash(tmp_path, OWNER, tasks, Bash(command))

    assert (answer["exit"], answer["stdout"]) == (0, "done\n")


def test_a_cancel_ends_the_command_and_the_call(tmp_path: Path, tasks: TaskTable) -> None:
    hooks: Queue[Callable[[], None]] = Queue()
    context = msgspec.structs.replace(cancel_ctx([]), on_cancel=hooks.put)
    with ThreadPoolExecutor() as pool:
        started = time.monotonic()
        call = pool.submit(bash, tmp_path, OWNER, tasks, Bash("sleep 30"), context)
        kill = hooks.get(timeout=5)

        kill()

        answer = call.result(timeout=5)
        assert time.monotonic() - started < 5
        assert answer["exit"] == -signal.SIGKILL
