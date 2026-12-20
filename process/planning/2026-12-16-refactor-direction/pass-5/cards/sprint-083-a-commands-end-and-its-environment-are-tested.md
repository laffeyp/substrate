---
id: 083
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 083 — a command's deadline and its environment are tested as a caller sees them

## scope

`tests/substrate_tools/test_bash_deadline.py` and `tests/substrate_tools/test_bash_environment.py` call `bash` with a table of their own, set the environment through `monkeypatch`, and import at the top.

## prerequisites

- 066 (the module under test)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/substrate_tools/test_bash_deadline.py`
- `tests/substrate_tools/test_bash_environment.py`
- `tests/conftest.py`, the fixture `released`
- `tests/support/shell_exclusions.py`
- `tests/support/python_home.py`
- `src/substrate/testing_support/tool_arguments.py`, `cancel_ctx`

## signal contract

### Emits

- none; tests only

### Consumes

- the files under `context_files`

### Invariants

- Every assertion of both files stays.

## artifact contract

### Files created

- none

### Files modified

- `tests/substrate_tools/test_bash_deadline.py`
- `tests/substrate_tools/test_bash_environment.py`

### Edits

**`test_bash_deadline.py`**, the whole file. New:

```python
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
```

**`test_bash_environment.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that bash leaves the names it is given out of the shell it starts, and keeps the rest."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest

from substrate_tools.background_tasks import TaskTable
from substrate_tools.shell_tool import Bash, bash
from tests.support.python_home import BUNDLE
from tests.support.shell_exclusions import SHELL_EXCLUSIONS


def _answer(root: Path, command: str) -> dict[str, Any]:
    return bash(
        root,
        "test",
        TaskTable(root / "bash"),
        Bash(command),
        environment_exclusions=SHELL_EXCLUSIONS,
    )


@pytest.fixture
def names_in_the_shell(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> dict[str, str]:
    for name in SHELL_EXCLUSIONS:
        monkeypatch.setenv(name, "left out")
    monkeypatch.setenv("KEEP_ME", "still-here")
    output = str(_answer(tmp_path, "env")["stdout"])
    return dict(line.split("=", 1) for line in output.splitlines() if "=" in line)


def test_the_names_given_are_left_out_of_the_shell(names_in_the_shell: dict[str, str]) -> None:
    assert names_in_the_shell.keys().isdisjoint(SHELL_EXCLUSIONS)


def test_every_other_name_stays_in_the_shell(names_in_the_shell: dict[str, str]) -> None:
    assert names_in_the_shell["KEEP_ME"] == "still-here"


def test_a_shell_gets_no_python_home_once_the_program_released_its_own(
    released: None, tmp_path: Path
) -> None:
    answer = _answer(tmp_path, 'printf "%s" "${PYTHONHOME-unset}"')
    assert "unset" in str(answer) and BUNDLE not in str(answer)
```

### Content assertions

- `sh -c '! grep -nE "os\.environ|^    import |: list = \[\]|: dict = " tests/substrate_tools/test_bash_deadline.py tests/substrate_tools/test_bash_environment.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/substrate_tools/test_bash_deadline.py tests/substrate_tools/test_bash_environment.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,E722,BLE001,S110,B904,PT011 tests/substrate_tools/test_bash_deadline.py tests/substrate_tools/test_bash_environment.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/substrate_tools/test_bash_deadline.py tests/substrate_tools/test_bash_environment.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/substrate_tools/test_bash_deadline.py tests/substrate_tools/test_bash_environment.py` returns 0

## observation contract

None; the tests are the check. They run real commands.

## rules

- 9: the one import inside a test is gone, because `monkeypatch` sets and clears the environment.
- 20: the thread of the cancelled call belongs to a pool that a `with` ends.
- 21: each test checks one behavior, and the limit has a case for each bad value.

## done criteria

Neither file touches the environment by hand or starts a thread without an owner.

## notes

Build correction (E5, 2026-12-20): the cancellation test keeps the original total elapsed-time assertion of under five seconds, measured before the call starts. The environment tests keep the original `KEEP_ME=still-here` value assertion and the check that the complete bash answer contains `unset` and no `BUNDLE` path. The earlier card dropped these assertions and added an unrelated `PATH` assertion.

`PYTHONHOME` is out of the shell because `released` takes it out of the program's environment, as the app does when it starts.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
