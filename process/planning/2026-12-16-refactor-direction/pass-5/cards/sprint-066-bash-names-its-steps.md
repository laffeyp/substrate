---
id: 066
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 066 — `bash` names its steps

## scope

In `src/substrate_tools/shell_tool.py` `bash` starts a command, waits for it and tells what came of it, each in a function of its own. A small class holds what has been read and reported of the output. The two time limits are written once.

## prerequisites

- 064 (`ProgressReporter`)
- 065 (changes the module)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate_tools/shell_tool.py`, as card 065 leaves it
- `src/substrate_tools/background_tasks.py`, as card 065 leaves it
- `src/substrate_tools/tool.py`, as card 064 leaves it
- the tests `tests/substrate_tools/test_b*.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `bash`, `bash_output`, `bash_stop` and `bash_tasks` keep their signatures, and their answers keep their keys, in their order, and their texts.
- A command that begins with `sleep` is killed at its time limit; every other one moves to the background.
- Each whole line is reported as it comes, and the rest of the output last, with `eof=True`, unless the command goes on in the background. A report that fails ends the reports and not the command.
- A cancel kills the command's group while the call waits for it, and not after.
- The schema a model is shown does not change.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate_tools/shell_tool.py`

### Edits

The whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Defines the bash tool and the tools that read, stop and list its background tasks."""

from __future__ import annotations

import os
import subprocess
import threading
import time
from enum import Enum, auto
from pathlib import Path
from typing import Annotated, Any, Final

from msgspec import Meta, Struct

from substrate_tools.background_tasks import Task, TaskStatus, TaskTable, kill_group, read_since
from substrate_tools.tool import ProgressReporter, ToolContext
from substrate_tools.utils import as_boolean

BASH_DEFAULT_TIMEOUT_S: Final[float] = 120.0
BASH_MAX_TIMEOUT_S: Final[float] = 600
_STDOUT_BYTES = 48_000
_STDERR_CHARS = 48_000
_TASK_OUTPUT_BYTES = 8_000
_PROGRESS_BYTES = 1 << 20
_POLL_SECONDS = 0.05
_END_SECONDS = 5


class Bash(Struct, frozen=True):
    cmd: str
    timeout_s: Annotated[float, Meta(gt=0, le=BASH_MAX_TIMEOUT_S)] = BASH_DEFAULT_TIMEOUT_S
    run_in_background: bool = False


class BashOutput(Struct, frozen=True):
    task_id: str
    offset: Annotated[int, Meta(ge=0)] = 0
    err_offset: Annotated[int, Meta(ge=0)] = 0


class BashStop(Struct, frozen=True):
    task_id: str


class BashTasks(Struct, frozen=True):
    pass


class _Ending(Enum):
    EXITED = auto()
    KILLED = auto()
    GOES_ON = auto()


class _Shown:
    def __init__(self, text: str, *, is_cut: bool) -> None:
        self._text = text
        self._is_cut = is_cut

    @property
    def text(self) -> str:
        return self._text

    @property
    def is_cut(self) -> bool:
        return self._is_cut


class _LineReports:
    def __init__(self, output: Path, report: ProgressReporter) -> None:
        self._output = output
        self._report = report
        self._bytes_read = 0
        self._chars_sent = 0
        self._unfinished_line = ""
        self._has_failed = False

    def send_whole_lines(self) -> None:
        text, self._bytes_read = read_since(self._output, self._bytes_read, _PROGRESS_BYTES)
        *lines, self._unfinished_line = (self._unfinished_line + text).split("\n")
        for line in lines:
            self._send(f"{line}\n", eof=False)

    def send_the_rest(self) -> None:
        self._send(self._unfinished_line, eof=True)

    def _send(self, chunk: str, *, eof: bool) -> None:
        if self._has_failed:
            return
        try:
            self._report(chunk, offset=self._chars_sent, eof=eof)
        except Exception:  # noqa: BLE001 — progress is advisory; a broken reporter must not sink the tool
            self._has_failed = True
        self._chars_sent += len(chunk)


def _report_to_nobody(chunk: str, *, offset: int, eof: bool) -> None:
    return None


def kill_process_group(proc: subprocess.Popen[Any]) -> None:
    kill_group(proc.pid)


def bash(
    root: Path,
    owner: str,
    tasks: TaskTable,
    args: Bash,
    ctx: ToolContext | None = None,
    *,
    environment_exclusions: frozenset[str] = frozenset(),
) -> dict[str, Any]:
    timeout_s = float(args.timeout_s)
    if not 0 < timeout_s <= BASH_MAX_TIMEOUT_S:
        raise ValueError(
            f"bash: timeout_s must be in (0, {BASH_MAX_TIMEOUT_S:g}], got {args.timeout_s!r}"
        )
    in_background = as_boolean(args.run_in_background)
    task = _start(root, owner, tasks, str(args.cmd), environment_exclusions)
    if in_background:
        tasks.add(task)
        return {
            "task_id": task.task_id,
            "status": TaskStatus.RUNNING,
            "pid": task.pid,
            "stdout_file": str(task.stdout_file),
            "stderr_file": str(task.stderr_file),
        }
    ending = _wait(task, timeout_s, ctx)
    return _answer(task, tasks, ending, timeout_s)


def _start(
    root: Path, owner: str, tasks: TaskTable, command: str, environment_exclusions: frozenset[str]
) -> Task:
    task_id, stdout_file, stderr_file = tasks.new_files(owner)
    environment = {
        name: value for name, value in os.environ.items() if name not in environment_exclusions
    }
    with stdout_file.open("wb") as stdout, stderr_file.open("wb") as stderr:
        proc = subprocess.Popen(  # noqa: S602 — explicit agent shell tool (opt-in, not CI)
            command,
            shell=True,
            stdin=subprocess.DEVNULL,
            stdout=stdout,
            stderr=stderr,
            cwd=str(root),
            start_new_session=True,
            env=environment,
        )
    return Task(
        task_id=task_id,
        owner=owner,
        command=command,
        proc=proc,
        stdout_file=stdout_file,
        stderr_file=stderr_file,
        started_at=time.time(),
    )


def _wait(task: Task, timeout_s: float, context: ToolContext | None) -> _Ending:
    has_returned = threading.Event()

    def kill_while_waiting() -> None:
        if not has_returned.is_set():
            kill_group(task.pid)

    report: ProgressReporter = _report_to_nobody
    if context is not None:
        context.on_cancel(kill_while_waiting)
        report = context.report_progress
    reports = _LineReports(task.stdout_file, report)
    deadline = time.monotonic() + timeout_s
    while task.proc.poll() is None and time.monotonic() < deadline:
        reports.send_whole_lines()
        time.sleep(_POLL_SECONDS)
    reports.send_whole_lines()
    ending = _end(task)
    has_returned.set()
    if ending is not _Ending.GOES_ON:
        reports.send_the_rest()
    return ending


def _end(task: Task) -> _Ending:
    if task.proc.poll() is not None:
        return _Ending.EXITED
    if not task.command.lstrip().startswith("sleep"):
        return _Ending.GOES_ON
    kill_group(task.pid)
    task.proc.wait(timeout=_END_SECONDS)
    return _Ending.KILLED


def _answer(task: Task, tasks: TaskTable, ending: _Ending, timeout_s: float) -> dict[str, Any]:
    stdout = _first_bytes(task.stdout_file)
    complaints = task.stderr_file.read_text(encoding="utf-8", errors="replace")
    answer: dict[str, Any] = {"exit": task.proc.returncode, "stdout": stdout.text}
    stays = True
    if ending is _Ending.KILLED:
        stays = False
        answer["timed_out"] = True
        complaints += (
            f"\n[bash: killed after {timeout_s:g} s, with every process it started; pass a larger "
            f"timeout_s (max {BASH_MAX_TIMEOUT_S:g}) or run_in_background=true]"
        )
    elif ending is _Ending.GOES_ON:
        answer.update({"exit": None, "moved_to_background": True, "task_id": task.task_id})
        complaints += (
            f"\n[bash: still running after {timeout_s:g} s; moved to the background as "
            f"{task.task_id}. Read it with bash_output, stop it with bash_stop]"
        )
    elif task.poll() == TaskStatus.RUNNING:
        answer["background_task_id"] = task.task_id
        complaints += (
            "\n[bash: the shell exited but processes it started are still running, now background "
            f"task {task.task_id}. Read them with bash_output, stop them with bash_stop]"
        )
    else:
        stays = False
    stderr = _last_characters(complaints, task.stderr_file)
    answer["stderr"] = stderr.text
    if stays:
        tasks.add(task)
        return answer
    cut = ((task.stdout_file, stdout), (task.stderr_file, stderr))
    tasks.discard_files(task, keep=frozenset(file for file, shown in cut if shown.is_cut))
    return answer


def _first_bytes(output: Path) -> _Shown:
    text, _ = read_since(output, 0, _STDOUT_BYTES)
    size = output.stat().st_size if output.exists() else 0
    if size <= _STDOUT_BYTES:
        return _Shown(text, is_cut=False)
    marker = (
        f"\n[bash: stdout cut to its first {_STDOUT_BYTES:,} of {size:,} bytes; "
        f"the whole output is in {output}. Read it with read_file, or narrow the command "
        "with head, tail or grep]"
    )
    return _Shown(text + marker, is_cut=True)


def _last_characters(complaints: str, file: Path) -> _Shown:
    if len(complaints) <= _STDERR_CHARS:
        return _Shown(complaints, is_cut=False)
    marker = (
        f"[bash: stderr cut to its last {_STDERR_CHARS:,} of {len(complaints):,} "
        f"characters; the whole of it is in {file}]\n"
    )
    return _Shown(marker + complaints[-_STDERR_CHARS:], is_cut=True)


def _read_from(given: int, name: str) -> int:
    offset = int(given)
    if offset < 0:
        raise ValueError(f"bash_output: {name} must be >= 0, got {given!r}")
    return offset


def bash_output(
    owner: str, tasks: TaskTable, args: BashOutput, ctx: ToolContext | None = None
) -> dict[str, Any]:
    task = tasks.get(owner, str(args.task_id))
    offset = _read_from(args.offset, "offset")
    err_offset = _read_from(args.err_offset, "err_offset")
    stdout, next_offset = read_since(task.stdout_file, offset, _TASK_OUTPUT_BYTES)
    stderr, next_err_offset = read_since(task.stderr_file, err_offset, _TASK_OUTPUT_BYTES)
    described = task.describe()
    return {
        "task_id": task.task_id,
        "status": described["status"],
        "exit": described["exit"],
        "stopped_because": described["stopped_because"],
        "runtime_s": described["runtime_s"],
        "stdout": stdout,
        "stderr": stderr,
        "next_offset": next_offset,
        "next_err_offset": next_err_offset,
    }


def bash_stop(
    owner: str, tasks: TaskTable, args: BashStop, ctx: ToolContext | None = None
) -> dict[str, Any]:
    task = tasks.get(owner, str(args.task_id))
    tasks.stop_for_the_model(task, "stopped with bash_stop")
    return task.describe()


def bash_tasks(
    owner: str, tasks: TaskTable, args: BashTasks, ctx: ToolContext | None = None
) -> list[dict[str, Any]]:
    return [task.describe() for task in tasks.tasks_of(owner)]
```

### Content assertions

- `sh -c '! grep -n "NamedTuple" src/substrate_tools/shell_tool.py'`
- `sh -c 'test "$(grep -c "120.0" src/substrate_tools/shell_tool.py)" -eq 1'`
- `uv run --locked --extra dev --python 3.12 python -c 'import msgspec; from substrate_tools.shell_tool import Bash; from substrate_tools.tool_arguments import arguments_schema; limit = arguments_schema(Bash)["properties"]["timeout_s"]["maximum"]; assert msgspec.json.encode(limit) == b"600"'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate_tools/shell_tool.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,E722,BLE001,S110,B904,SIM115 src/substrate_tools/shell_tool.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate_tools/shell_tool.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate_tools` returns 0
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/substrate_tools tests/topologies/tool_loop tests/topologies/coding_flow/test_coding_gate_kills_its_group.py tests/test_structure.py` returns 0

## observation contract

The tests run real commands: each ending, the two cuts with the files they leave, the files that are discarded, the lines as they come, a broken reporter, a cancel, and the recorded table of `bash_cases`.

## rules

- 14: `bash` says the three steps, and each step does one.
- 15: `_LineReports` holds what was read, what was sent and whether the reporter failed, with the code that changes them.
- 16: 120 and 600 stood in the Struct and in the constants; the Struct reads the constants now. How a wait ended is an `Enum`.
- 19: the one broad catch is around the call of the reporter, and says why.

## done criteria

No function of the module is longer than `_answer`, and none changes a variable of another.

## notes

Build correction (E5, 2026-12-20): `_Shown` shows its constructor under rule 15 and keeps its fields read-only. Every caller already passes `is_cut` by name. No caller uses tuple operations. If the earlier version of this card is already built, apply only this class replacement and remove `NamedTuple` from its typing import, preserve later edits, and run this card's assertions and commands before committing the correction.

`BASH_MAX_TIMEOUT_S` is written `600`, not `600.0`, because the number stands in the schema a model is shown, and `600.0` would be written out so there.

The offset that follows a failed report is not read again, because no report is sent after it.

`_read_from` calls `int` on an argument whose type says `int`, because a model may send `"4"`; the recorded table has that case.

`tasks.add` comes after the two output texts are read, where it came between them. It only puts the task in the table.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One file, one concept.
