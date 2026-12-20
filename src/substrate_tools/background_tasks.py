# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tracks the bash tool's background commands by owner: their output files, status and end."""

from __future__ import annotations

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


class TaskStatus(StrEnum):
    RUNNING = "running"
    EXITED = "exited"
    STOPPED = "stopped"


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

    def describe(self) -> dict[str, Any]:
        status = self.poll()
        return {
            "task_id": self.task_id,
            "command": self.command,
            "status": status,
            "exit": self.exit_code if status == TaskStatus.EXITED else None,
            "stopped_because": self.stopped_because or None,
            "pid": self.pid,
            "runtime_s": round((self.ended_at or time.time()) - self.started_at, 1),
            "stdout_file": str(self.stdout_file),
            "stderr_file": str(self.stderr_file),
        }


class TaskTable:
    def __init__(self, base: Path, output_cap_bytes: int = OUTPUT_CAP_BYTES) -> None:
        self._base = base
        self._cap = output_cap_bytes
        self._tasks: dict[str, Task] = {}
        self._lock = threading.Lock()
        self._monitor: threading.Thread | None = None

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
