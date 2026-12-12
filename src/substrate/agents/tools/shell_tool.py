# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey

from __future__ import annotations

import os
import subprocess
from pathlib import Path
from typing import Annotated, Any, Final

from msgspec import Meta, Struct

from substrate.agents.tools.background_tasks import Task, TaskStatus, TaskTable, read_since
from substrate.agents.tools.tool import ToolContext, as_boolean


class Bash(Struct, frozen=True):
    """bash's arguments, in the order of the recorded positional list. `Meta` states the
    `timeout_s` bound for the model-facing schema only; the body keeps its own range check, which
    owns the error text."""

    cmd: str
    timeout_s: Annotated[float, Meta(gt=0, le=600)] = 120.0
    run_in_background: bool = False


class BashOutput(Struct, frozen=True):
    """bash_output's arguments, in the order of the recorded positional list. The body keeps
    `_offset_arg`, which owns the `>= 0` error text."""

    task_id: str
    offset: Annotated[int, Meta(ge=0)] = 0
    err_offset: Annotated[int, Meta(ge=0)] = 0


class BashStop(Struct, frozen=True):
    """bash_stop's arguments, in the order of the recorded positional list."""

    task_id: str


class BashTasks(Struct, frozen=True):
    """bash_tasks takes no arguments."""


# bash's deadline. Claude Code's Bash tool is the reference: each call takes an
# optional timeout, 2 minutes by default and 10 at most, measured over the whole command. Before
# this, the 60 s limit applied only after stdout closed, so a background process holding the pipe
# (`server &`) blocked the tool, and with it the whole turn, until something outside killed it.
BASH_DEFAULT_TIMEOUT_S: Final[float] = 120.0
BASH_MAX_TIMEOUT_S: Final[float] = 600.0


def kill_process_group(proc: subprocess.Popen[Any]) -> None:
    """SIGKILL the process group `proc` leads (the shell and everything it started)."""
    import os
    import signal

    try:
        os.killpg(proc.pid, signal.SIGKILL)
    except (ProcessLookupError, PermissionError):
        pass


# how much of a foreground command's output `bash` returns; a cut is always marked.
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
    """Bash tool: `bash(cmd, timeout_s?, run_in_background?)` (UI sprints 101, 103).

    The command runs in its own process group with stdout and stderr written to files (never
    pipes, which a backgrounded child can hold open). The behaviour follows Claude Code's Bash
    tool (code.claude.com/docs/en/tools-reference, "Background commands"):

    - `run_in_background=true`: returns `{task_id, status, stdout_file, stderr_file, pid}` at
      once; read it with `bash_output`, stop it with `bash_stop`.
    - foreground: returns `{exit, stdout, stderr}` when the shell exits, posting each stdout line as
      ToolProgress while it runs. `timeout_s` (default 120, max 600) bounds the wait. At the
      deadline a command moves to the background (`moved_to_background: true` and a `task_id`),
      unless it starts with `sleep`, which is killed (`timed_out: true`).
    - a shell that exits while processes it started are still alive (`server &`): those processes
      become a background task named in `background_task_id`, so they can be read, stopped, and are
      stopped with their owner.
    """
    import time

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
            start_new_session=True,  # own process group: a kill reaches backgrounded children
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

    def _cancel() -> None:  # the user's interrupt: stop a command still in the foreground
        if in_foreground["yes"]:
            kill_process_group(proc)

    if ctx is not None:
        ctx.on_cancel(_cancel)
    emit_progress = ctx is not None  # a broken emitter flips this off for the rest of the run
    offset = 0  # bytes read from the stdout file so far
    emitted = 0  # characters already posted as ToolProgress: the next chunk's offset
    pending = ""
    deadline = time.monotonic() + timeout_s

    def _pump() -> None:
        nonlocal offset, emitted, pending, emit_progress
        chunk, offset = read_since(out_path, offset, 1 << 20)
        if not chunk or not emit_progress or ctx is None:  # `ctx is None` only narrows the type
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
        # Claude Code's exception: a timed-out `sleep` is stopped, not backgrounded.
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
        # the model must know it saw part of the output (it once read 222 lines of 4,000 and
        # answered 222).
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
    """`bash_output(task_id, offset=0, err_offset=0)`: a background task's status and its output
    after the given byte offsets (8 KB each at most); pass back `next_offset` to read on."""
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
    """`bash_stop(task_id)`: kill the task's process group and everything it started."""
    task = tasks.get(owner, str(args.task_id))
    tasks.stop(task, "stopped with bash_stop", by_model=True)
    return task.describe()


def bash_tasks(
    owner: str, tasks: TaskTable, args: BashTasks, ctx: ToolContext | None = None
) -> list[dict[str, Any]]:
    """`bash_tasks()`: this owner's background tasks, running and ended."""
    del args
    return [t.describe() for t in tasks.tasks_of(owner)]
