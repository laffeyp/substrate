---
id: 082
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 082 — what a command leaves behind is tested on a table of its own

## scope

`tests/substrate_tools/test_background_task_table.py` and `tests/substrate_tools/test_bash_cut_marker.py` test each on a table in the test's folder, name the error each expects, and also test that an ended task is reported once, and not at all when the model stopped it.

## prerequisites

- 065, 066 (the modules under test)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/substrate_tools/test_background_task_table.py`
- `tests/substrate_tools/test_bash_cut_marker.py`
- `src/substrate_tools/background_tasks.py`, as card 065 leaves it
- `src/substrate/testing_support/background_task_start.py`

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

- `tests/substrate_tools/test_background_task_table.py`
- `tests/substrate_tools/test_bash_cut_marker.py`

### Edits

**`test_background_task_table.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the bash task table: whose tasks it holds, the files it keeps and what it reports."""

from __future__ import annotations

import time
from collections.abc import Iterator
from pathlib import Path

import pytest

from substrate.testing_support.background_task_start import start_background_task
from substrate_tools.background_tasks import Task, TaskStatus, TaskTable
from substrate_tools.shell_tool import Bash, BashOutput, BashStop, bash, bash_output, bash_stop
from substrate_tools.suite import file_and_shell_suite

OWNER = "o"


@pytest.fixture
def folder(tmp_path: Path) -> Path:
    return tmp_path / "bash"


@pytest.fixture
def tasks(folder: Path) -> Iterator[TaskTable]:
    table = TaskTable(folder)
    yield table
    table.stop_all("test teardown")


def _start(root: Path, tasks: TaskTable, command: str = "sleep 30") -> Task:
    suite = file_and_shell_suite(root, owner=OWNER, tasks=tasks, environment_exclusions=frozenset())
    return tasks.get(OWNER, start_background_task(suite, command))


def _wait_for_the_end(task: Task) -> None:
    deadline = time.monotonic() + 10
    while task.poll() == TaskStatus.RUNNING and time.monotonic() < deadline:
        time.sleep(0.02)


def _files(folder: Path) -> list[Path]:
    return sorted(path for path in folder.rglob("*") if path.is_file())


def test_two_tables_do_not_share_tasks(tmp_path: Path, tasks: TaskTable) -> None:
    task = _start(tmp_path, tasks)

    with pytest.raises(KeyError, match="no background task"):
        TaskTable(tmp_path / "bash").get(OWNER, task.task_id)


def test_a_table_needs_its_folder() -> None:
    with pytest.raises(TypeError, match="base"):
        TaskTable()  # type: ignore[call-arg]


def test_every_stop_needs_its_reason(tasks: TaskTable) -> None:
    with pytest.raises(TypeError, match="because"):
        tasks.stop_owner(OWNER)  # type: ignore[call-arg]
    with pytest.raises(TypeError, match="because"):
        tasks.stop_all()  # type: ignore[call-arg]


def test_a_table_writes_under_the_folder_it_is_given(
    tmp_path: Path, folder: Path, tasks: TaskTable
) -> None:
    assert _start(tmp_path, tasks).stdout_file.parent.parent == folder


def test_an_unknown_task_is_named_for_its_owner(tasks: TaskTable) -> None:
    with pytest.raises(KeyError, match="no background task 'bg_nope' for this owner"):
        bash_output(OWNER, tasks, BashOutput("bg_nope"))


def test_a_foreground_call_leaves_no_output_files(
    tmp_path: Path, folder: Path, tasks: TaskTable
) -> None:
    answer = bash(tmp_path, OWNER, tasks, Bash("echo hi; echo err 1>&2"))

    assert answer["stdout"] == "hi\n"
    assert _files(folder) == []


def test_a_timed_out_sleep_leaves_no_output_files(
    tmp_path: Path, folder: Path, tasks: TaskTable
) -> None:
    answer = bash(tmp_path, OWNER, tasks, Bash("sleep 30", timeout_s=0.2))

    assert answer["timed_out"] is True
    assert _files(folder) == []


def test_a_call_moved_to_the_background_keeps_its_output_files(
    tmp_path: Path, folder: Path, tasks: TaskTable
) -> None:
    answer = bash(tmp_path, OWNER, tasks, Bash("echo seen; sleep 30", timeout_s=0.3))

    assert answer["moved_to_background"] is True
    assert len(_files(folder)) == 2
    assert tasks.get(OWNER, answer["task_id"]).stdout_file.read_text() == "seen\n"


def test_a_call_whose_stdout_was_cut_keeps_the_file_its_marker_names(
    tmp_path: Path, folder: Path, tasks: TaskTable
) -> None:
    answer = bash(tmp_path, OWNER, tasks, Bash("seq 1 12000; echo err 1>&2"))

    (kept,) = _files(folder)
    assert kept.suffix == ".out"
    assert f"the whole output is in {kept}" in answer["stdout"]


def test_an_ended_task_is_reported_once_with_the_end_of_its_output(
    tmp_path: Path, tasks: TaskTable
) -> None:
    task = _start(tmp_path, tasks, "echo first; echo last; echo oh 1>&2")
    _wait_for_the_end(task)

    (report,) = tasks.drain_ended(OWNER, tail_chars=5)

    assert (report["task_id"], report["status"], report["exit"]) == (task.task_id, "exited", 0)
    assert (report["stdout_tail"], report["stderr_tail"]) == ("last\n", "oh\n")
    assert tasks.drain_ended(OWNER) == []


def test_a_task_the_model_stopped_is_not_reported_to_it(tmp_path: Path, tasks: TaskTable) -> None:
    told, untold = _start(tmp_path, tasks), _start(tmp_path, tasks)

    bash_stop(OWNER, tasks, BashStop(told.task_id))
    tasks.stop(untold, "the app stopped it")

    assert [report["task_id"] for report in tasks.drain_ended(OWNER)] == [untold.task_id]
```

**`test_bash_cut_marker.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that bash marks where it cut a long stdout or stderr."""

from __future__ import annotations

import re
from pathlib import Path

from substrate_tools.background_tasks import TaskTable
from substrate_tools.shell_tool import Bash, bash


def _run(root: Path, command: str) -> dict[str, object]:
    return bash(root, "test", TaskTable(root / "bash"), Bash(command))


def test_long_stdout_is_cut_with_a_marker_naming_the_whole(tmp_path: Path) -> None:
    stdout = str(_run(tmp_path, "seq 1 12000")["stdout"])

    marker = re.search(
        r"\[bash: stdout cut to its first 48,000 of ([\d,]+) bytes; the whole output is in (\S+)\.",
        stdout,
    )
    assert marker, stdout[-300:]
    whole = "".join(f"{i}\n" for i in range(1, 12001))
    assert int(marker.group(1).replace(",", "")) == len(whole)
    assert Path(marker.group(2)).read_text() == whole


def test_long_stderr_is_cut_with_a_marker(tmp_path: Path) -> None:
    answer = _run(tmp_path, "seq 1 20000 1>&2")

    assert str(answer["stderr"]).startswith("[bash: stderr cut to its last 48,000 of ")


def test_short_output_has_no_marker(tmp_path: Path) -> None:
    answer = _run(tmp_path, "echo hi; echo err 1>&2")

    assert answer["stdout"] == "hi\n"
    assert answer["stderr"] == "err\n"
```

### Content assertions

- `sh -c '! grep -nE "substrate_home|SHELL_EXCLUSIONS" tests/substrate_tools/test_background_task_table.py tests/substrate_tools/test_bash_cut_marker.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/substrate_tools/test_background_task_table.py tests/substrate_tools/test_bash_cut_marker.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,E722,BLE001,S110,B904,PT011 tests/substrate_tools/test_background_task_table.py tests/substrate_tools/test_bash_cut_marker.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/substrate_tools/test_background_task_table.py tests/substrate_tools/test_bash_cut_marker.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/substrate_tools/test_background_task_table.py tests/substrate_tools/test_bash_cut_marker.py` returns 0

## observation contract

None; the tests are the check. They run real commands.

## rules

- 12: `start_background_task` starts the task of the table's own tests.
- 21: each test has its own table, names the error it expects, and checks one behavior.

## done criteria

Both files pass, with two behaviors tested that had no test in substrate.

## notes

`drain_ended` was tested in substrate-ui alone. Card 065 gives the stop the model asks for a method of its own, and the last test holds what that method is for.

`match` reads a `KeyError` through its `str`, which puts quotes around the text; a search finds the text inside them.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
