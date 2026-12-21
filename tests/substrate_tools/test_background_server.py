# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests a server in the background: the next command reaches it, and a stop frees its port."""

from __future__ import annotations

import socket
import time
from collections.abc import Iterator
from pathlib import Path

import pytest

from substrate_tools.background_tasks import TaskStatus, TaskTable
from substrate_tools.shell_tool import Bash, BashOutput, BashStop, bash, bash_output, bash_stop

HOST = "127.0.0.1"
OWNER = "test"
WAIT_SECONDS = 10


@pytest.fixture
def tasks(tmp_path: Path) -> Iterator[TaskTable]:
    table = TaskTable(tmp_path / "bash")
    yield table
    table.stop_all("test teardown")


@pytest.fixture
def port() -> int:
    with socket.socket() as probe:
        probe.bind((HOST, 0))
        return int(probe.getsockname()[1])


def _is_served(port: int) -> bool:
    with socket.socket() as probe:
        probe.settimeout(0.5)
        return probe.connect_ex((HOST, port)) == 0


def _becomes(port: int, *, is_served: bool) -> bool:
    deadline = time.monotonic() + WAIT_SECONDS
    while _is_served(port) is not is_served and time.monotonic() < deadline:
        time.sleep(0.05)
    return _is_served(port) is is_served


def test_a_server_is_started_read_reached_and_stopped(
    tmp_path: Path, tasks: TaskTable, port: int
) -> None:
    (tmp_path / "hello.txt").write_text("hello from the server\n")
    serve = f"python3 -m http.server {port} --bind {HOST}"

    started = bash(tmp_path, OWNER, tasks, Bash(serve, run_in_background=True))
    assert started["status"] == "running"
    assert _becomes(port, is_served=True)

    read = bash_output(OWNER, tasks, BashOutput(started["task_id"]))
    assert (read["task_id"], read["status"]) == (started["task_id"], "running")

    fetched = bash(tmp_path, OWNER, tasks, Bash(f"curl -s http://{HOST}:{port}/hello.txt"))
    assert fetched["exit"] == 0
    assert "hello from the server" in fetched["stdout"]

    stopped = bash_stop(OWNER, tasks, BashStop(started["task_id"]))
    assert stopped["status"] == "stopped"
    assert _becomes(port, is_served=False)
    assert all(task.poll() != TaskStatus.RUNNING for task in tasks.tasks_of(OWNER))
