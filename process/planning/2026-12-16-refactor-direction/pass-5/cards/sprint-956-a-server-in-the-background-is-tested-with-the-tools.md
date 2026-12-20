---
id: 956
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 956 — a server in the background is tested with the tools

*Committed in substrate.*

## scope

`tests/substrate_tools/test_background_server.py` tests a server that `bash` starts in the background: it is read while it runs, the next command reaches it, and a stop frees its port. The test comes from substrate-ui, where `test_background_four_steps.py` checks these tools and nothing of the app. Card 957 takes it out there.

## prerequisites

- 061, 065, 066 (the modules under test)
- 081 (leaves `test_background_commands.py` as the notes below read it)
- 324 (leaves the ruff codes of `tests/`)

## context_files

- `../standards/python-form.md`, rules 10, 12 and 21
- `../sdd-kit-3/AGENTS.md`
- `src/substrate_tools/background_tasks.py`, `src/substrate_tools/shell_tool.py`
- `tests/substrate_tools/test_background_commands.py`, as card 081 leaves it
- `../substrate-ui/tests/orchestration/background_work/test_background_four_steps.py`

## signal contract

### Emits

- none; a test only

### Consumes

- the files under `context_files`

### Invariants

- The four steps stay in one test and in their order: start, read, fetch, stop.
- Every assertion of the old test is in the new one. The notes pair them.
- The table of tasks stands in `tmp_path`. Nothing is written under the state root.
- No file of `src/` changes.

## artifact contract

### Files created

- `tests/substrate_tools/test_background_server.py`

### Files modified

- none

### Edits

**`tests/substrate_tools/test_background_server.py`**, new:

```python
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
```

Then `git add tests/substrate_tools/test_background_server.py`.

### Content assertions

- `sh -c '! grep -nEi "substrate_home|sprint|positional" tests/substrate_tools/test_background_server.py'`
- `test "$(git diff HEAD --name-only)" = "tests/substrate_tools/test_background_server.py"`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/substrate_tools/test_background_server.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,E722,BLE001,S110,B904,PT011 tests/substrate_tools/test_background_server.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/substrate_tools/test_background_server.py` returns 0
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/substrate_tools/test_background_server.py tests/test_structure.py` returns 0

## observation contract

None; the test is the check. It starts a real server on a free port of this machine and stops it.

## rules

- 10: a test stands in the folder of the module whose behavior it checks.
- 12: the fixture `tasks` ends what a failed test leaves, as in the tests beside it.
- 21: the test is named for the behavior, and gives the tools the arguments a caller gives.

## done criteria

The four steps pass in substrate, on a table in the test's own folder.

## notes

What this test checks and `test_background_commands.py` does not:

- a command in the foreground runs while a task of the same owner goes on, and reaches what that task serves;
- a task started in the background reads as `running` while it runs. The test there that reads `running` has a child the shell left behind;
- a stop frees the port the task held. The tests there look at process ids.

| Old assertion | New |
| --- | --- |
| the start says `running` | the same |
| "the server listens", which raised when it never came | `_becomes(port, is_served=True)` |
| the read names the task and says `running` | the same, as one pair |
| the fetch exits 0 and holds the page | the same, in two lines |
| the stop says `stopped` | the same |
| "the port is free", which raised when it never came | `_becomes(port, is_served=False)` |
| no task of the owner is running | the same, against `TaskStatus` |

The old test looked for the id in the table when the answer had none. `bash` always gives it for a background command, so that branch is gone. The wait is 10 seconds where it was 15, as in the tests beside it.

`curl` must be on the machine, as it had to be for the old test. No other test of substrate starts it.

Run with today's module names at `c8944615` of substrate-ui, the file passed in 0.13 seconds (the deck).

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
