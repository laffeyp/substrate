# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Defines the bash tool and the tools that read, stop and list its background tasks."""

from __future__ import annotations

import os
import signal
import subprocess
import time
from pathlib import Path
from typing import Annotated, Any, Final

from msgspec import Meta, Struct

from substrate_tools.background_tasks import Task, TaskStatus, TaskTable, read_since
from substrate_tools.tool import ToolContext
from substrate_tools.utils import as_boolean


class Bash(Struct, frozen=True):
    cmd: str
    timeout_s: Annotated[float, Meta(gt=0, le=600)] = 120.0
    run_in_background: bool = False


class BashOutput(Struct, frozen=True):
    task_id: str
    offset: Annotated[int, Meta(ge=0)] = 0
    err_offset: Annotated[int, Meta(ge=0)] = 0


class BashStop(Struct, frozen=True):
    task_id: str


class BashTasks(Struct, frozen=True):
    pass


BASH_DEFAULT_TIMEOUT_S: Final[float] = 120.0
BASH_MAX_TIMEOUT_S: Final[float] = 600.0


def kill_process_group(proc: subprocess.Popen[Any]) -> None:
    try:
        os.killpg(proc.pid, signal.SIGKILL)
    except (ProcessLookupError, PermissionError):
        pass


_BASH_STDOUT_BYTES = 48000
_BASH_STDERR_CHARS = 48000


def bash(
    root: Path,
    owner: str,
    tasks: TaskTable,
    args: Bash,
    ctx: ToolContext | None = None,
    *,
    environment_exclusions: frozenset[str] = frozenset(),
) -> dict[str, Any]:
    command = str(args.cmd)
    timeout_s = float(args.timeout_s)
    if not 0 < timeout_s <= BASH_MAX_TIMEOUT_S:
        raise ValueError(
            f"bash: timeout_s must be in (0, {BASH_MAX_TIMEOUT_S:g}], got {args.timeout_s!r}"
        )
    background = as_boolean(args.run_in_background)
    task_id, out_path, err_path = tasks.new_files(owner)
    env = {k: v for k, v in os.environ.items() if k not in environment_exclusions}
    with out_path.open("wb") as out_f, err_path.open("wb") as err_f:
        proc = subprocess.Popen(  # noqa: S602 — explicit agent shell tool (opt-in, not CI)
            command,
            shell=True,
            stdin=subprocess.DEVNULL,
            stdout=out_f,
            stderr=err_f,
            cwd=str(root),
            start_new_session=True,
            env=env,
        )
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
    if background:
        tasks.add(task)
        return {
            "task_id": task_id,
            "status": TaskStatus.RUNNING,
            "pid": proc.pid,
            "stdout_file": str(out_path),
            "stderr_file": str(err_path),
        }

    in_foreground = {"yes": True}

    def _cancel() -> None:
        if in_foreground["yes"]:
            kill_process_group(proc)

    if ctx is not None:
        ctx.on_cancel(_cancel)
    emit_progress = ctx is not None
    offset = 0
    emitted = 0
    pending = ""
    deadline = time.monotonic() + timeout_s

    def _pump() -> None:
        nonlocal offset, emitted, pending, emit_progress
        chunk, offset = read_since(out_path, offset, 1 << 20)
        if not chunk or not emit_progress or ctx is None:
            return
        pending += chunk
        *lines, pending = pending.split("\n")
        for line in lines:
            try:
                ctx.report_progress(chunk=line + "\n", offset=emitted, eof=False)
            except Exception:  # noqa: BLE001 — progress is advisory; a broken emitter must NOT sink the tool
                emit_progress = False
                return
            emitted += len(line) + 1

    while proc.poll() is None and time.monotonic() < deadline:
        _pump()
        time.sleep(0.05)
    _pump()
    shell_done = proc.poll() is not None
    if not shell_done and command.lstrip().startswith("sleep"):
        kill_process_group(proc)
        proc.wait(timeout=5)
        shell_done = True
        timed_out = True
    else:
        timed_out = False
    in_foreground["yes"] = False
    if emit_progress and ctx is not None and (shell_done or timed_out):
        try:
            ctx.report_progress(chunk=pending, offset=emitted, eof=True)
        except Exception:  # noqa: BLE001, S110 — see above
            pass
    stdout_text, _ = read_since(out_path, 0, _BASH_STDOUT_BYTES)
    stdout_size = out_path.stat().st_size if out_path.exists() else 0
    kept: set[Path] = set()
    if stdout_size > _BASH_STDOUT_BYTES:
        kept.add(out_path)
        stdout_text += (
            f"\n[bash: stdout cut to its first {_BASH_STDOUT_BYTES:,} of {stdout_size:,} bytes; "
            f"the whole output is in {out_path}. Read it with read_file, or narrow the command "
            "with head, tail or grep]"
        )
    stderr_full = err_path.read_text(encoding="utf-8", errors="replace")
    result: dict[str, Any] = {"exit": proc.returncode, "stdout": stdout_text}
    if timed_out:
        result["timed_out"] = True
        stderr_full += (
            f"\n[bash: killed after {timeout_s:g} s, with every process it started; pass a larger "
            f"timeout_s (max {BASH_MAX_TIMEOUT_S:g}) or run_in_background=true]"
        )
    elif not shell_done:
        tasks.add(task)
        result.update({"exit": None, "moved_to_background": True, "task_id": task_id})
        stderr_full += (
            f"\n[bash: still running after {timeout_s:g} s; moved to the background as {task_id}. "
            "Read it with bash_output, stop it with bash_stop]"
        )
    elif task.poll() == TaskStatus.RUNNING:
        tasks.add(task)
        result["background_task_id"] = task_id
        stderr_full += (
            f"\n[bash: the shell exited but processes it started are still running, now background "
            f"task {task_id}. Read them with bash_output, stop them with bash_stop]"
        )
    if len(stderr_full) > _BASH_STDERR_CHARS:
        kept.add(err_path)
        stderr_full = (
            f"[bash: stderr cut to its last {_BASH_STDERR_CHARS:,} of {len(stderr_full):,} "
            f"characters; the whole of it is in {err_path}]\n" + stderr_full[-_BASH_STDERR_CHARS:]
        )
    result["stderr"] = stderr_full
    if "task_id" not in result and "background_task_id" not in result:
        tasks.discard_files(task, keep=frozenset(kept))
    return result


def _offset_arg(raw: Any, name: str) -> int:
    value = int(raw)
    if value < 0:
        raise ValueError(f"bash_output: {name} must be >= 0, got {raw!r}")
    return value


def bash_output(
    owner: str, tasks: TaskTable, args: BashOutput, ctx: ToolContext | None = None
) -> dict[str, Any]:
    task = tasks.get(owner, str(args.task_id))
    offset = _offset_arg(args.offset, "offset")
    err_offset = _offset_arg(args.err_offset, "err_offset")
    out, next_offset = read_since(task.stdout_file, offset, 8000)
    err, next_err = read_since(task.stderr_file, err_offset, 8000)
    info = task.describe()
    return {
        "task_id": task.task_id,
        "status": info["status"],
        "exit": info["exit"],
        "stopped_because": info["stopped_because"],
        "runtime_s": info["runtime_s"],
        "stdout": out,
        "stderr": err,
        "next_offset": next_offset,
        "next_err_offset": next_err,
    }


def bash_stop(
    owner: str, tasks: TaskTable, args: BashStop, ctx: ToolContext | None = None
) -> dict[str, Any]:
    task = tasks.get(owner, str(args.task_id))
    tasks.stop(task, "stopped with bash_stop", by_model=True)
    return task.describe()


def bash_tasks(
    owner: str, tasks: TaskTable, args: BashTasks, ctx: ToolContext | None = None
) -> list[dict[str, Any]]:
    del args
    return [t.describe() for t in tasks.tasks_of(owner)]
