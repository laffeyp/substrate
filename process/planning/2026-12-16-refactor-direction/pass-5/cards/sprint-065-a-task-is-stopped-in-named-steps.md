---
id: 065
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 065 — a background task is stopped in named steps

## scope

In `src/substrate_tools/background_tasks.py` reading the list of processes, finding a command's family in it and killing it are three functions. A stop the model asked for has a method of its own in place of the flag `by_model`. A task's process is its one source for the process's number. `shell_tool.py` uses them.

## prerequisites

- 061 (moves both modules)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate_tools/background_tasks.py`
- `src/substrate_tools/shell_tool.py`
- `tests/substrate_tools/test_background_commands.py`
- `tests/substrate_tools/test_background_task_table.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- A stop kills the command's group and every process that descends from it, also one that left the group.
- `TaskTable.stop(task, because)`, `stop_owner`, `stop_all`, `drain_ended`, `get`, `tasks_of`, `Task.poll` and `Task.describe` keep what they take and give.
- A task the model stopped is not reported to it again.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate_tools/background_tasks.py`
- `src/substrate_tools/shell_tool.py`

### Edits

Line numbers are those of the files at `de6c351f`; card 061 changes only the name of the package.

**`background_tasks.py`**, lines 7–59, from `import hashlib` to the end of `_descendants`. New:

```python
import hashlib
import os
import signal
import subprocess
import threading
import time
import uuid
from collections import defaultdict
from contextlib import suppress
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path
from typing import Any

OUTPUT_CAP_BYTES = 5 * 1024**3
_MONITOR_INTERVAL_S = 1.0
_PS_SECONDS = 5
_END_SECONDS = 5


class _Process:
    def __init__(self, pid: int, parent: int, group: int) -> None:
        self._pid = pid
        self._parent = parent
        self._group = group

    @property
    def pid(self) -> int:
        return self._pid

    @property
    def parent(self) -> int:
        return self._parent

    @property
    def group(self) -> int:
        return self._group


def _group_alive(pgid: int) -> bool:
    try:
        os.killpg(pgid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True


def kill_group(pgid: int) -> None:
    with suppress(ProcessLookupError, PermissionError):
        os.killpg(pgid, signal.SIGKILL)


def _running_processes() -> list[_Process]:
    try:
        listing = subprocess.run(
            ["ps", "-axo", "pid=,ppid=,pgid="], capture_output=True, text=True, timeout=_PS_SECONDS
        ).stdout
    except (OSError, subprocess.TimeoutExpired):
        return []
    rows = [line.split() for line in listing.splitlines()]
    return [_Process(*map(int, row)) for row in rows if len(row) == 3]


def _family(processes: list[_Process], leader: int) -> set[int]:
    children: defaultdict[int, list[int]] = defaultdict(list)
    for process in processes:
        children[process.parent].append(process.pid)
    family = {process.pid for process in processes if leader in (process.pid, process.group)}
    waiting = [leader, *family]
    while waiting:
        started = [pid for pid in children[waiting.pop()] if pid not in family]
        family.update(started)
        waiting.extend(started)
    return family
```

**`background_tasks.py`**, lines 68–103, from `@dataclass` to the end of `output_bytes`. New:

```python
@dataclass
class Task:
    task_id: str
    owner: str
    command: str
    proc: subprocess.Popen[bytes]
    stdout_file: Path
    stderr_file: Path
    started_at: float
    ended_at: float | None = None
    exit_code: int | None = None
    stopped_because: str = ""
    reported: bool = False

    @property
    def pid(self) -> int:
        return self.proc.pid

    def poll(self) -> TaskStatus:
        if self.stopped_because:
            return TaskStatus.STOPPED
        self.exit_code = self.proc.poll()
        if self.exit_code is None or _group_alive(self.pid):
            return TaskStatus.RUNNING
        if self.ended_at is None:
            self.ended_at = time.time()
        return TaskStatus.EXITED

    def output_bytes(self) -> int:
        size = 0
        for file in (self.stdout_file, self.stderr_file):
            with suppress(OSError):
                size += file.stat().st_size
        return size
```

**`background_tasks.py`**, lines 128–232, from `def _dir_for` to the end of `drain_ended`. New:

```python
    def _folder_of(self, owner: str) -> Path:
        folder = self._base / hashlib.sha1(owner.encode(), usedforsecurity=False).hexdigest()[:16]
        folder.mkdir(parents=True, exist_ok=True)
        return folder

    def new_files(self, owner: str) -> tuple[str, Path, Path]:
        task_id = "bg_" + uuid.uuid4().hex[:8]
        folder = self._folder_of(owner)
        stdout_file, stderr_file = folder / f"{task_id}.out", folder / f"{task_id}.err"
        stdout_file.touch()
        stderr_file.touch()
        return task_id, stdout_file, stderr_file

    def discard_files(self, task: Task, *, keep: frozenset[Path] = frozenset()) -> None:
        for file in (task.stdout_file, task.stderr_file):
            if file not in keep:
                file.unlink(missing_ok=True)

    def add(self, task: Task) -> Task:
        with self._lock:
            self._tasks[task.task_id] = task
        self._ensure_monitor()
        return task

    def get(self, owner: str, task_id: str) -> Task:
        with self._lock:
            task = self._tasks.get(task_id)
        if task is None or task.owner != owner:
            raise KeyError(f"no background task {task_id!r} for this owner")
        return task

    def _every_task(self) -> list[Task]:
        with self._lock:
            return list(self._tasks.values())

    def tasks_of(self, owner: str) -> list[Task]:
        return [task for task in self._every_task() if task.owner == owner]

    def stop(self, task: Task, because: str) -> None:
        if task.poll() != TaskStatus.RUNNING:
            return
        family = _family(_running_processes(), task.pid)
        kill_group(task.pid)
        for pid in family:
            with suppress(ProcessLookupError, PermissionError):
                os.kill(pid, signal.SIGKILL)
        with suppress(subprocess.TimeoutExpired):
            task.proc.wait(timeout=_END_SECONDS)
        task.stopped_because = because
        task.ended_at = time.time()

    def stop_for_the_model(self, task: Task, because: str) -> None:
        if task.poll() == TaskStatus.RUNNING:
            task.reported = True
        self.stop(task, because)

    def stop_owner(self, owner: str, because: str) -> int:
        return self._stop_running(self.tasks_of(owner), because)

    def stop_all(self, because: str) -> int:
        return self._stop_running(self._every_task(), because)

    def _stop_running(self, tasks: list[Task], because: str) -> int:
        running = [task for task in tasks if task.poll() == TaskStatus.RUNNING]
        for task in running:
            self.stop(task, because)
        return len(running)

    def _ensure_monitor(self) -> None:
        with self._lock:
            if self._monitor is not None and self._monitor.is_alive():
                return
            self._monitor = threading.Thread(target=self._watch, daemon=True)
            self._monitor.start()

    def _watch(self) -> None:
        while True:
            time.sleep(_MONITOR_INTERVAL_S)
            for task in self._every_task():
                if task.poll() == TaskStatus.RUNNING and task.output_bytes() > self._cap:
                    self._stop_over_cap(task)

    def _stop_over_cap(self, task: Task) -> None:
        passed = f"its output passed {self._cap} bytes"
        with suppress(OSError), task.stderr_file.open("a") as file:
            file.write(f"\n[bash: stopped after {passed}]\n")
        self.stop(task, passed)

    def drain_ended(self, owner: str, tail_chars: int = 500) -> list[dict[str, Any]]:
        ended = [
            task
            for task in self.tasks_of(owner)
            if not task.reported and task.poll() != TaskStatus.RUNNING
        ]
        for task in ended:
            task.reported = True
        return [
            {
                **task.describe(),
                "stdout_tail": _tail(task.stdout_file, tail_chars),
                "stderr_tail": _tail(task.stderr_file, tail_chars),
            }
            for task in ended
        ]
```

**`background_tasks.py`**, lines 235–252, `_tail` and `read_since`. New:

```python
def _tail(path: Path, chars: int) -> str:
    try:
        size = path.stat().st_size
        with path.open("rb") as file:
            file.seek(max(0, size - chars * 4))
            return file.read().decode("utf-8", "replace")[-chars:]
    except OSError:
        return ""


def read_since(path: Path, offset: int, limit: int) -> tuple[str, int]:
    try:
        with path.open("rb") as file:
            file.seek(offset)
            data = file.read(limit)
    except OSError:
        return "", offset
    return data.decode("utf-8", "replace"), offset + len(data)
```

`describe` and the constructor of `TaskTable` stay as they are.

**`shell_tool.py`**, lines 7–16. Old:

```python
import os
import signal
import subprocess
import time
from pathlib import Path
from typing import Annotated, Any, Final

from msgspec import Meta, Struct

from substrate_tools.background_tasks import Task, TaskStatus, TaskTable, read_since
```

New:

```python
import os
import subprocess
import time
from pathlib import Path
from typing import Annotated, Any, Final

from msgspec import Meta, Struct

from substrate_tools.background_tasks import Task, TaskStatus, TaskTable, kill_group, read_since
```

**`shell_tool.py`**, lines 45–49. Old:

```python
def kill_process_group(proc: subprocess.Popen[Any]) -> None:
    try:
        os.killpg(proc.pid, signal.SIGKILL)
    except (ProcessLookupError, PermissionError):
        pass
```

New:

```python
def kill_process_group(proc: subprocess.Popen[Any]) -> None:
    kill_group(proc.pid)
```

**`shell_tool.py`**, lines 85–95. Old:

```python
    task = Task(
        task_id=task_id,
        owner=owner,
        command=command,
        pid=proc.pid,
        pgid=proc.pid,
        stdout_file=out_path,
        stderr_file=err_path,
        started_at=time.time(),
        proc=proc,
    )
```

New:

```python
    task = Task(
        task_id=task_id,
        owner=owner,
        command=command,
        proc=proc,
        stdout_file=out_path,
        stderr_file=err_path,
        started_at=time.time(),
    )
```

**`shell_tool.py`**, line 230. Old:

```python
    tasks.stop(task, "stopped with bash_stop", by_model=True)
```

New:

```python
    tasks.stop_for_the_model(task, "stopped with bash_stop")
```

### Content assertions

- `sh -c '! grep -n "NamedTuple" src/substrate_tools/background_tasks.py'`
- `sh -c '! git grep -nE "by_model|pgid=proc" -- src/substrate_tools'`
- `sh -c 'test "$(git grep -h "os.killpg(pgid, signal.SIGKILL)" -- src/substrate_tools | wc -l)" -eq 1'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate_tools/background_tasks.py src/substrate_tools/shell_tool.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,E722,BLE001,S110,B904,SIM115 src/substrate_tools/background_tasks.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate_tools/background_tasks.py src/substrate_tools/shell_tool.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate_tools` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/substrate_tools tests/topologies/coding_flow/test_coding_gate_kills_its_group.py tests/test_structure.py` returns 0

## observation contract

The tests run real commands. `bash_stop` ends a child that called `setsid()`, a child left by a shell that exited ends with its owner, and a command that writes past the cap is stopped and says so.

## rules

- 12: the group is killed in one function; it was written in both modules. `stop_owner` and `stop_all` stop through one `_stop_running`.
- 14: reading `ps`, finding the family and killing it are separate, and the flag that made one stop do two things is gone.
- 16: the number of a command's process was held three times, in `pid`, `pgid` and `proc`. A command is started in a session of its own, so its group has its number.
- 18: `_family` takes values and returns values.

## done criteria

`stop` reads as four steps, and no method takes a boolean.

## notes

Build correction (E5, 2026-12-20): `_Process` shows its constructor under rule 15 and keeps its fields read-only. Its callers construct it with three values and read its named fields; none uses tuple operations. If the earlier version of this card is already built, apply only this class replacement and remove `NamedTuple` from its typing import, preserve later edits, and run this card's assertions and commands before committing the correction.

`Task` stays a `@dataclass` until the annotations come out after pass 6 (direction 27). Its one constructor call, in `shell_tool.py`, always gave `proc`, so the branch for a task without one goes.

`_family` walks from the leader down; the old loop walked up from every process, 64 steps at the most. Both find the processes that have the leader or a member of its group above them.

The thread that watches the output belongs to the table and lives as long as the program, as it did.

`describe` gives a dict because it is the answer the model reads and the app shows, key by key.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept.
