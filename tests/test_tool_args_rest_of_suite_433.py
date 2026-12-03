# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Sprint 433: edit_file, write_file, bash, bash_output, bash_stop, bash_tasks, web_fetch, add and mul
read typed args Structs decoded from the UNCHANGED recorded positional list. For each, a verbatim copy of
the pre-seam list body (from HEAD before this sprint) is the byte reference: the recorded ToolCall.args,
the ToolResult payload bytes, the error type and text are identical, and args_schema(Struct) equals the
tool's pre-437 schema literal entry (tests/fixtures/tool_schemas_437.json). Bodies that write or start tasks run against a fresh fixture per call and
compare the resulting file tree as well as the return value."""

from __future__ import annotations

import inspect
import os
import re
import shutil
import subprocess
import time
import urllib.parse
import urllib.request
from collections.abc import Callable
from pathlib import Path
from typing import Any, Final

import msgspec
import pytest
from tests.support.tool_bytes import (
    Case,
    assert_schema_matches_literal,
    assert_tool_bytes_identical,
    positional,
)

from substrate.topologies.tool_loop import tools as T
from substrate.topologies.tool_loop.background import TABLE, Task, TaskStatus, read_since
from substrate.topologies.tool_loop.tools import (
    _BASH_STDERR_CHARS,
    _BASH_STDOUT_BYTES,
    _SUBSTRATE_LAUNCH_VARS,
    _WEB_FETCH_MAX_BYTES,
    BASH_DEFAULT_TIMEOUT_S,
    BASH_MAX_TIMEOUT_S,
    Tool,
    _as_bool,
    _resolve,
    full_suite,
    kill_process_group,
)

# The pre-seam `_old_bash` below called three ambient helpers that sprint 442 removed from
# `tools.py`. They steer cancellation and progress only (side effects that write none of the
# compared recorded bytes), so the oracle keeps local stand-ins: no progress context (`get()` is
# None, so `_pump` returns before emitting) and a no-op cancel registration.


class _NoProgressCtx:
    @staticmethod
    def get() -> None:
        return None


_BASH_PROGRESS_CTX = _NoProgressCtx()


def _emit_bash_progress(ctx: Any, *, chunk: str, offset: int, eof: bool) -> None:
    return None


def on_tool_cancel(hook: Any) -> None:
    return None


# ── verbatim copies of the pre-seam list bodies (the byte reference) ──────────────────────────────


def _old_add(a: list[Any]) -> int:
    return int(a[0]) + int(a[1])


def _old_mul(a: list[Any]) -> int:
    return int(a[0]) * int(a[1])


def _old_web_fetch(a: list[Any]) -> str:  # no path arg — the workspace root doesn't apply
    url = str(a[0])
    if urllib.parse.urlsplit(url).scheme not in ("http", "https"):
        raise ValueError(f"web_fetch takes an http(s) URL, not {url!r}")  # no file:, ftp:, data:
    req = urllib.request.Request(url, headers={"User-Agent": "substrate-tool-loop"})  # noqa: S310 — scheme checked above
    with urllib.request.urlopen(req, timeout=20) as r:  # noqa: S310 — scheme checked above
        body: str = r.read(_WEB_FETCH_MAX_BYTES).decode("utf-8", "replace")
        length = getattr(r, "headers", {}).get("Content-Length") if hasattr(r, "headers") else None
        if length is not None:
            try:
                total = int(length)
            except (TypeError, ValueError):
                total = 0
            if total > _WEB_FETCH_MAX_BYTES:
                body += (
                    f"\n… [page is {total} bytes; web_fetch returns the first "
                    f"{_WEB_FETCH_MAX_BYTES}]"
                )
        return body


def _old_edit_file(root: Path, a: list[Any]) -> str:
    # the primary code tool across all three agents: a surgical search/replace, not a full rewrite
    # (aider EditBlock / Cline edit_file). Canonical `str_replace` semantics: replace EXACTLY ONE
    # occurrence — error on 0 OR >1. A first-occurrence replace silently edits the WRONG region when
    # `search` is not unique (the `y = 1` corrupting `y = 1234` class); rejecting is the fix the
    # swebench applier already made (KIT_DIARY #15). A missing/ambiguous search is a typed failure,
    # not a crash and not a silent mis-splice.
    path, search, replace = _resolve(root, a[0]), str(a[1]), str(a[2])
    replace_all = _as_bool(a[3]) if len(a) > 3 and a[3] is not None else False
    text = path.read_text(encoding="utf-8")
    n = text.count(search)
    if n == 0:
        raise ValueError(f"edit_file: search text not found in {path}")
    if n > 1 and not replace_all:
        # default stays UNIQUE-or-error (guards the `y = 1` corrupting `y = 1234` mis-splice class);
        # replace_all is the explicit opt-out for a deliberate rename-everywhere (Claude Code parity).
        raise ValueError(
            f"edit_file: search text is not unique in {path} ({n} occurrences) — add surrounding "
            "context to match one place, or pass replace_all=true to change every occurrence"
        )
    path.write_text(text.replace(search, replace), encoding="utf-8")
    return f"edited {path} ({n} replacement{'s' if n != 1 else ''})"


def _old_write_file(root: Path, a: list[Any]) -> str:
    path = _resolve(root, a[0])
    path.parent.mkdir(parents=True, exist_ok=True)  # a nested path in a fresh workspace just works
    path.write_text(str(a[1]), encoding="utf-8")
    return f"wrote {len(str(a[1]))} bytes to {path}"


def _old_bash(root: Path, owner: str, a: list[Any]) -> dict[str, Any]:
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
      stopped with the session.
    """
    import time

    from substrate.topologies.tool_loop.background import TABLE

    command = str(a[0])
    timeout_s = BASH_DEFAULT_TIMEOUT_S
    if len(a) > 1 and a[1] is not None:
        timeout_s = float(a[1])
        if not 0 < timeout_s <= BASH_MAX_TIMEOUT_S:
            raise ValueError(
                f"bash: timeout_s must be in (0, {BASH_MAX_TIMEOUT_S:g}], got {a[1]!r}"
            )
    background = len(a) > 2 and a[2] is not None and _as_bool(a[2])
    task_id, out_path, err_path = TABLE.new_files(owner)
    # Sprint 513: a session's shell must not inherit the server's launch variables.
    # `SUBSTRATE_PYTHONHOME` in particular leaks to `uv run python` as `PYTHONHOME`
    # and makes it import the encodings module from the wrong home.
    env = {k: v for k, v in os.environ.items() if k not in _SUBSTRATE_LAUNCH_VARS}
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
        TABLE.add(task)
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

    on_tool_cancel(_cancel)
    ctx = _BASH_PROGRESS_CTX.get()
    offset = 0  # bytes read from the stdout file so far
    emitted = 0  # characters already posted as ToolProgress: the next chunk's offset
    pending = ""
    deadline = time.monotonic() + timeout_s

    def _pump() -> None:
        nonlocal offset, emitted, pending, ctx
        chunk, offset = read_since(out_path, offset, 1 << 20)
        if not chunk or ctx is None:
            return
        pending += chunk
        *lines, pending = pending.split("\n")
        for line in lines:
            try:
                _emit_bash_progress(ctx, chunk=line + "\n", offset=emitted, eof=False)
            except Exception:  # noqa: BLE001 — progress is advisory; a broken emitter must NOT sink the tool
                ctx = None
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
    if ctx is not None and (shell_done or timed_out):
        try:
            _emit_bash_progress(ctx, chunk=pending, offset=emitted, eof=True)
        except Exception:  # noqa: BLE001, S110 — see above
            pass
    stdout_text, _ = read_since(out_path, 0, _BASH_STDOUT_BYTES)
    stdout_size = out_path.stat().st_size if out_path.exists() else 0
    if stdout_size > _BASH_STDOUT_BYTES:
        # K295: the model must know it saw part of the output (it once read 222 lines of 4,000 and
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
        TABLE.add(task)
        result.update({"exit": None, "moved_to_background": True, "task_id": task_id})
        stderr_full += (
            f"\n[bash: still running after {timeout_s:g} s; moved to the background as {task_id}. "
            "Read it with bash_output, stop it with bash_stop]"
        )
    elif task.poll() == TaskStatus.RUNNING:
        TABLE.add(task)
        result["background_task_id"] = task_id
        stderr_full += (
            f"\n[bash: the shell exited but processes it started are still running, now background "
            f"task {task_id}. Read them with bash_output, stop them with bash_stop]"
        )
    if len(stderr_full) > _BASH_STDERR_CHARS:
        stderr_full = (
            f"[bash: stderr cut to its last {_BASH_STDERR_CHARS:,} of {len(stderr_full):,} "
            f"characters; the whole of it is in {err_path}]\n" + stderr_full[-_BASH_STDERR_CHARS:]
        )
    result["stderr"] = stderr_full
    return result


def _old_offset_arg(a: list[Any], i: int, name: str) -> int:
    if len(a) <= i or a[i] is None:
        return 0
    value = int(a[i])
    if value < 0:
        raise ValueError(f"bash_output: {name} must be >= 0, got {a[i]!r}")
    return value


def _old_bash_output(owner: str, a: list[Any]) -> dict[str, Any]:
    """`bash_output(task_id, offset=0, err_offset=0)`: a background task's status and its output
    after the given byte offsets (8 KB each at most); pass back `next_offset` to read on."""
    from substrate.topologies.tool_loop.background import TABLE

    task = TABLE.get(owner, str(a[0]))
    offset = _old_offset_arg(a, 1, "offset")
    err_offset = _old_offset_arg(a, 2, "err_offset")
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


def _old_bash_stop(owner: str, a: list[Any]) -> dict[str, Any]:
    """`bash_stop(task_id)`: kill the task's process group and everything it started."""
    from substrate.topologies.tool_loop.background import TABLE

    task = TABLE.get(owner, str(a[0]))
    TABLE.stop(task, "stopped with bash_stop", by_model=True)
    return task.describe()


def _old_bash_tasks(owner: str, a: list[Any]) -> list[dict[str, Any]]:
    """`bash_tasks()`: this session's background tasks, running and ended."""
    from substrate.topologies.tool_loop.background import TABLE

    del a
    return [t.describe() for t in TABLE.tasks_of(owner)]


# ── fixtures ──────────────────────────────────────────────────────────────────────────────────────

OWNER: Final[str] = "test:tool_args_433"
TASKS_OWNER: Final[str] = "test:tool_args_433:tasks"  # bash_tasks lists a whole owner
_VOLATILE: Final[frozenset[str]] = frozenset(
    {"task_id", "pid", "stdout_file", "stderr_file", "background_task_id", "runtime_s"}
)


@pytest.fixture(autouse=True)
def _stop_tasks() -> Any:
    yield
    TABLE.stop_owner(OWNER, "test teardown")
    TABLE.stop_owner(TASKS_OWNER, "test teardown")


def _norm(value: Any) -> Any:
    """A task's id, pid, files and runtime differ between any two runs; every other key is compared."""
    if isinstance(value, str):
        return re.sub(r"bg_[0-9a-f]{8}", "bg_<n>", value)  # the id also appears in the stderr notes
    if isinstance(value, dict):
        return {k: ("<n>" if k in _VOLATILE else _norm(v)) for k, v in value.items()}
    if isinstance(value, list):
        return [_norm(v) for v in value]
    return value


def _snapshot(ws: Path) -> dict[str, str]:
    return {
        str(p.relative_to(ws)): p.read_text(encoding="utf-8")
        for p in sorted(ws.rglob("*"))
        if p.is_file()
    }


def _fixture_ws(ws: Path) -> None:
    if ws.exists():
        shutil.rmtree(ws)
    ws.mkdir()
    (ws / "code.py").write_text("old = 1\nold = old + old\n", encoding="utf-8")
    (ws / "uniq.py").write_text("alpha\nbeta\n", encoding="utf-8")
    (ws / "dir").mkdir()


def _stateful(ws: Path, call: Callable[[Any], Any]) -> Callable[[Any], Any]:
    """Each call starts from the same file tree and reports the tree it left, with the return value."""

    def run(a: Any) -> Any:
        _fixture_ws(ws)
        result = call(a)
        return [result, _snapshot(ws)]

    return run


def _suite(ws: Path, *, wrap: dict[str, Callable[[Any], Any]] | None = None) -> dict[str, Tool]:
    suite = full_suite(ws, owner=OWNER)
    for name, wrapper in (wrap or {}).items():
        suite[name] = suite[name]._replace(run=wrapper)
    return suite


def _fresh_task(ws: Path, owner: str = OWNER) -> str:
    """A background task that has printed `hello` and is still running."""
    r = T._bash(
        ws, owner, positional(T.Bash, ["echo hello; sleep 30", None, True])
    )  # the migrated body, only to start a task
    task = TABLE.get(owner, r["task_id"])
    end = time.monotonic() + 5
    while time.monotonic() < end and task.stdout_file.stat().st_size == 0:
        time.sleep(0.02)
    return str(r["task_id"])


# ── the nine tools, old vs new ────────────────────────────────────────────────────────────────────


def test_migrated_tools_carry_their_structs_and_no_other_tool_does() -> None:
    suite = full_suite(".")
    assert {n: t.args_type for n, t in suite.items() if t.args_type is not None} == {
        "read_file": T.ReadFile,
        "read_image": T.ReadImage,
        "fetch_url_image": T.FetchUrlImage,
        "list_dir": T.ListDir,
        "glob": T.Glob,
        "grep": T.Grep,
        "web_fetch": T.WebFetch,
        "edit_file": T.EditFile,
        "write_file": T.WriteFile,
        "bash": T.Bash,
        "bash_output": T.BashOutput,
        "bash_stop": T.BashStop,
        "bash_tasks": T.BashTasks,
        "add": T.Add,
        "mul": T.Mul,
    }
    assert T.CALCULATOR["add"].args_type is T.Add and T.CALCULATOR["mul"].args_type is T.Mul


def test_migrated_bodies_do_not_index_a_list() -> None:
    for fn in (
        T._add,
        T._mul,
        T._web_fetch,
        T._edit_file,
        T._write_file,
        T._bash,
        T._bash_output,
        T._bash_stop,
        T._bash_tasks,
    ):
        assert not re.search(r"\ba\[\d\]|\ba\[i\]", inspect.getsource(fn)), fn.__name__


def test_edit_file_bytes_identical(tmp_path: Path) -> None:
    ws = tmp_path / "ws"
    old = _stateful(ws, lambda a: _old_edit_file(ws, a))
    ws_new = tmp_path / "ws"
    suite = _suite(ws, wrap={})
    new_tool = suite["edit_file"]
    suite["edit_file"] = new_tool._replace(run=_stateful(ws_new, new_tool.run))
    cases: list[Case] = [
        (
            "unique",
            {"path": "uniq.py", "search": "beta", "replace": "BETA"},
            ["uniq.py", "beta", "BETA"],
        ),
        ("absolute path", {"path": str(ws / "uniq.py"), "search": "alpha", "replace": "A"}, None),
        (
            "not found",
            {"path": "uniq.py", "search": "zzz", "replace": "q"},
            ["uniq.py", "zzz", "q"],
        ),
        (
            "non-unique default",
            {"path": "code.py", "search": "old", "replace": "new"},
            ["code.py", "old", "new"],
        ),
        (
            "replace_all true",
            {"path": "code.py", "search": "old", "replace": "new", "replace_all": True},
            ["code.py", "old", "new", True],
        ),
        (
            "replace_all 'true'",
            {"path": "code.py", "search": "old", "replace": "new", "replace_all": "true"},
            ["code.py", "old", "new", "true"],
        ),
        (
            "replace_all 'false'",
            {"path": "code.py", "search": "old", "replace": "new", "replace_all": "false"},
            ["code.py", "old", "new", "false"],
        ),
        (
            "replace_all 'False'",
            {"path": "code.py", "search": "old", "replace": "new", "replace_all": "False"},
            ["code.py", "old", "new", "False"],
        ),
        (
            "replace_all '0'",
            {"path": "code.py", "search": "old", "replace": "new", "replace_all": "0"},
            ["code.py", "old", "new", "0"],
        ),
        (
            "replace_all 'no'",
            {"path": "code.py", "search": "old", "replace": "new", "replace_all": "no"},
            ["code.py", "old", "new", "no"],
        ),
        (
            "replace_all ''",
            {"path": "code.py", "search": "old", "replace": "new", "replace_all": ""},
            ["code.py", "old", "new", ""],
        ),
        (
            "replace_all 'off'",
            {"path": "code.py", "search": "old", "replace": "new", "replace_all": "off"},
            ["code.py", "old", "new", "off"],
        ),
        (
            "replace_all ' NO '",
            {"path": "code.py", "search": "old", "replace": "new", "replace_all": " NO "},
            None,
        ),
        (
            "replace_all false",
            {"path": "code.py", "search": "old", "replace": "new", "replace_all": False},
            ["code.py", "old", "new", False],
        ),
        (
            "replace_all 0",
            {"path": "code.py", "search": "old", "replace": "new", "replace_all": 0},
            ["code.py", "old", "new", 0],
        ),
        (
            "replace_all 1",
            {"path": "code.py", "search": "old", "replace": "new", "replace_all": 1},
            ["code.py", "old", "new", 1],
        ),
        (
            "replace_all null",
            {"path": "code.py", "search": "old", "replace": "new", "replace_all": None},
            None,
        ),
        (
            "replace_all on a unique match",
            {"path": "uniq.py", "search": "alpha", "replace": "z", "replace_all": "true"},
            None,
        ),
        ("missing file", {"path": "nope.py", "search": "a", "replace": "b"}, ["nope.py", "a", "b"]),
        ("path is a dir", {"path": "dir", "search": "a", "replace": "b"}, ["dir", "a", "b"]),
        ("empty search", {"path": "uniq.py", "search": "", "replace": "b"}, ["uniq.py", "", "b"]),
        (
            "empty replace",
            {"path": "uniq.py", "search": "beta", "replace": ""},
            ["uniq.py", "beta", ""],
        ),
        ("search not str", {"path": "code.py", "search": 1, "replace": "z"}, ["code.py", 1, "z"]),
        (
            "replace not str",
            {"path": "uniq.py", "search": "beta", "replace": 5},
            ["uniq.py", "beta", 5],
        ),
        ("path null", {"path": None, "search": "a", "replace": "b"}, [None, "a", "b"]),
        ("unknown key", {"path": "uniq.py", "search": "beta", "replace": "x", "bogus": 1}, None),
    ]
    assert_tool_bytes_identical(suite, "edit_file", old, cases)
    assert_schema_matches_literal(suite, "edit_file")


def test_write_file_bytes_identical(tmp_path: Path) -> None:
    ws = tmp_path / "ws"
    old = _stateful(ws, lambda a: _old_write_file(ws, a))
    suite = _suite(ws)
    new_tool = suite["write_file"]
    suite["write_file"] = new_tool._replace(run=_stateful(ws, new_tool.run))
    cases: list[Case] = [
        ("new file", {"path": "n.txt", "text": "hello"}, ["n.txt", "hello"]),
        ("nested path", {"path": "a/b/c.txt", "text": "x"}, ["a/b/c.txt", "x"]),
        ("overwrite", {"path": "uniq.py", "text": "replaced"}, ["uniq.py", "replaced"]),
        ("absolute", {"path": str(ws / "abs.txt"), "text": "abs"}, None),
        ("empty text", {"path": "e.txt", "text": ""}, ["e.txt", ""]),
        ("multibyte text", {"path": "u.txt", "text": "café ☃"}, ["u.txt", "café ☃"]),
        ("text not str", {"path": "i.txt", "text": 12345}, ["i.txt", 12345]),
        ("text null", {"path": "z.txt", "text": None}, ["z.txt", None]),
        ("path is a dir", {"path": "dir", "text": "x"}, ["dir", "x"]),
        ("path null", {"path": None, "text": "x"}, [None, "x"]),
        ("unknown key", {"path": "k.txt", "text": "x", "bogus": 1}, None),
    ]
    assert_tool_bytes_identical(suite, "write_file", old, cases)
    assert_schema_matches_literal(suite, "write_file")


class _Page:
    def __init__(self, body: bytes, length: str | None) -> None:
        self._body = body
        self.headers: dict[str, str] = {} if length is None else {"Content-Length": length}

    def read(self, amt: int | None = None) -> bytes:
        return self._body if amt is None else self._body[:amt]

    def __enter__(self) -> _Page:
        return self

    def __exit__(self, *_exc: Any) -> None:
        return None


def test_web_fetch_bytes_identical(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    big = b"x" * (_WEB_FETCH_MAX_BYTES + 100)

    def urlopen(req: Any, timeout: Any = None) -> _Page:
        url = req.full_url
        if "boom" in url:
            raise OSError("stubbed: connection refused")
        if "big" in url:
            return _Page(big, str(len(big)))
        if "badlen" in url:
            return _Page(b"body", "not-a-number")
        if "nolen" in url:
            return _Page(b"\xff\xfeno length", None)
        return _Page(b"hello " + url.encode(), str(6 + len(url)))

    monkeypatch.setattr(urllib.request, "urlopen", urlopen)
    cases: list[Case] = [
        ("http", {"url": "http://example.invalid/a"}, ["http://example.invalid/a"]),
        ("https", {"url": "https://example.invalid/a?q=1"}, ["https://example.invalid/a?q=1"]),
        ("over the cap", {"url": "http://example.invalid/big"}, ["http://example.invalid/big"]),
        (
            "bad content-length",
            {"url": "http://example.invalid/badlen"},
            ["http://example.invalid/badlen"],
        ),
        (
            "no content-length, bad utf-8",
            {"url": "http://example.invalid/nolen"},
            ["http://example.invalid/nolen"],
        ),
        (
            "connection error",
            {"url": "http://example.invalid/boom"},
            ["http://example.invalid/boom"],
        ),
        ("file scheme", {"url": "file:///etc/passwd"}, ["file:///etc/passwd"]),
        ("ftp scheme", {"url": "ftp://x/y"}, ["ftp://x/y"]),
        ("bare word", {"url": "example"}, ["example"]),
        ("url not str", {"url": 5}, [5]),
        ("url null", {"url": None}, [None]),
        ("unknown key", {"url": "http://example.invalid/a", "bogus": 1}, None),
    ]
    suite = _suite(tmp_path)
    assert_tool_bytes_identical(suite, "web_fetch", _old_web_fetch, cases)
    assert_schema_matches_literal(suite, "web_fetch")
    assert urllib.parse.urlsplit("http://x").scheme == "http"


def test_add_and_mul_bytes_identical() -> None:
    suite = dict(T.CALCULATOR)
    cases: list[Case] = [
        ("ints", {"a": 2, "b": 3}, [2, 3]),
        ("negative", {"a": -4, "b": 9}, [-4, 9]),
        ("big", {"a": 10**20, "b": 10**20}, [10**20, 10**20]),
        ("numeric strings", {"a": "7", "b": "6"}, ["7", "6"]),
        ("floats truncate", {"a": 2.9, "b": 3.9}, [2.9, 3.9]),
        ("bool", {"a": True, "b": 2}, [True, 2]),
        ("not numeric", {"a": "x", "b": 1}, ["x", 1]),
        ("float string", {"a": "2.5", "b": 1}, ["2.5", 1]),
        ("null a", {"a": None, "b": 1}, [None, 1]),
        ("null b", {"a": 1, "b": None}, [1, None]),
        ("unknown key", {"a": 1, "b": 2, "c": 3}, None),
    ]
    assert_tool_bytes_identical(suite, "add", _old_add, cases)
    assert_tool_bytes_identical(suite, "mul", _old_mul, cases)
    assert_schema_matches_literal(suite, "add")
    assert_schema_matches_literal(suite, "mul")


def test_bash_bytes_identical(tmp_path: Path) -> None:
    ws = tmp_path / "ws"
    ws.mkdir()
    flag = ws / "flag"
    base = full_suite(ws, owner=OWNER)["bash"]
    suite = _suite(ws, wrap={"bash": lambda s: _norm(base.run(s))})
    cases: list[Case] = [
        ("echo", {"cmd": "echo hi"}, ["echo hi"]),
        (
            "exit code",
            {"cmd": "echo out; echo err 1>&2; exit 3"},
            ["echo out; echo err 1>&2; exit 3"],
        ),
        ("runs in the workspace", {"cmd": "pwd; touch flag"}, None),
        ("cmd not str", {"cmd": 5}, [5]),
        ("cmd missing, gap-filled", {"timeout_s": 5}, [None, 5]),
        ("timeout number", {"cmd": "echo t", "timeout_s": 5}, ["echo t", 5]),
        ("timeout string", {"cmd": "echo t", "timeout_s": "5"}, ["echo t", "5"]),
        ("timeout float", {"cmd": "echo t", "timeout_s": 2.5}, ["echo t", 2.5]),
        ("timeout null", {"cmd": "echo t", "timeout_s": None}, None),
        ("timeout zero", {"cmd": "echo t", "timeout_s": 0}, ["echo t", 0]),
        ("timeout negative", {"cmd": "echo t", "timeout_s": -1}, ["echo t", -1]),
        ("timeout over max", {"cmd": "echo t", "timeout_s": BASH_MAX_TIMEOUT_S + 1}, None),
        ("timeout at max", {"cmd": "echo t", "timeout_s": BASH_MAX_TIMEOUT_S}, None),
        ("timeout not a number", {"cmd": "echo t", "timeout_s": "soon"}, ["echo t", "soon"]),
        ("timed out sleep", {"cmd": "sleep 30", "timeout_s": 0.3}, ["sleep 30", 0.3]),
        (
            "moved to background",
            {"cmd": "echo started; python3 -c 'import time; time.sleep(30)'", "timeout_s": 0.4},
            None,
        ),
        ("shell exits, child lives", {"cmd": "sleep 30 & echo up"}, ["sleep 30 & echo up"]),
        (
            "background true",
            {"cmd": "sleep 30", "run_in_background": True},
            ["sleep 30", None, True],
        ),
        ("background 'true'", {"cmd": "sleep 30", "run_in_background": "true"}, None),
        ("background 'false'", {"cmd": "echo fg", "run_in_background": "false"}, None),
        ("background 'no'", {"cmd": "echo fg", "run_in_background": "no"}, None),
        ("background false", {"cmd": "echo fg", "run_in_background": False}, None),
        ("background null", {"cmd": "echo fg", "run_in_background": None}, None),
        (
            "timeout + background",
            {"cmd": "sleep 30", "timeout_s": 5, "run_in_background": True},
            ["sleep 30", 5, True],
        ),
        ("unknown key", {"cmd": "echo hi", "bogus": 1}, None),
    ]
    assert_tool_bytes_identical(suite, "bash", lambda a: _norm(_old_bash(ws, OWNER, a)), cases)
    assert_schema_matches_literal(suite, "bash")
    assert flag.exists()


def _with_task(
    ws: Path, call: Callable[[Any], Any], put: Callable[[Any, str], Any]
) -> Callable[[Any], Any]:
    """Each call gets its own running task; the placeholder id `TID` becomes that task's id."""

    def run(a: Any) -> Any:
        tid = _fresh_task(ws)
        try:
            return _norm(call(put(a, tid)))
        finally:
            TABLE.stop_owner(OWNER, "case over")

    return run


def _put_list(a: list[Any], tid: str) -> list[Any]:
    return [tid if v == "TID" else v for v in a]


def _put_struct(a: Any, tid: str) -> Any:
    return msgspec.structs.replace(a, task_id=tid) if a.task_id == "TID" else a


def test_bash_output_bytes_identical(tmp_path: Path) -> None:
    ws = tmp_path / "ws"
    ws.mkdir()
    new_tool = full_suite(ws, owner=OWNER)["bash_output"]
    suite = _suite(ws, wrap={"bash_output": _with_task(ws, new_tool.run, _put_struct)})
    cases: list[Case] = [
        ("task only", {"task_id": "TID"}, ["TID"]),
        ("offset", {"task_id": "TID", "offset": 3}, ["TID", 3]),
        ("both offsets", {"task_id": "TID", "offset": 2, "err_offset": 1}, ["TID", 2, 1]),
        ("offset null via gap", {"task_id": "TID", "offset": None, "err_offset": 0}, None),
        ("offset string", {"task_id": "TID", "offset": "4"}, ["TID", "4"]),
        ("offset past the end", {"task_id": "TID", "offset": 9999}, ["TID", 9999]),
        ("offset negative", {"task_id": "TID", "offset": -1}, ["TID", -1]),
        ("err_offset negative", {"task_id": "TID", "offset": 0, "err_offset": -2}, ["TID", 0, -2]),
        ("offset not a number", {"task_id": "TID", "offset": "x"}, ["TID", "x"]),
        ("task_id gap-filled", {"offset": 1}, [None, 1]),
        ("unknown task", {"task_id": "bg_nope"}, ["bg_nope"]),
        ("task_id not str", {"task_id": 5}, [5]),
        ("unknown key", {"task_id": "TID", "bogus": 1}, None),
    ]
    assert_tool_bytes_identical(
        suite,
        "bash_output",
        _with_task(ws, lambda a: _old_bash_output(OWNER, a), _put_list),
        cases,
    )
    assert_schema_matches_literal(suite, "bash_output")


def test_bash_stop_bytes_identical(tmp_path: Path) -> None:
    ws = tmp_path / "ws"
    ws.mkdir()
    new_tool = full_suite(ws, owner=OWNER)["bash_stop"]
    suite = _suite(ws, wrap={"bash_stop": _with_task(ws, new_tool.run, _put_struct)})
    cases: list[Case] = [
        ("running task", {"task_id": "TID"}, ["TID"]),
        ("unknown task", {"task_id": "bg_nope"}, ["bg_nope"]),
        ("task_id not str", {"task_id": 5}, [5]),
        ("task_id null", {"task_id": None}, [None]),
        ("unknown key", {"task_id": "TID", "bogus": 1}, None),
    ]
    assert_tool_bytes_identical(
        suite,
        "bash_stop",
        _with_task(ws, lambda a: _old_bash_stop(OWNER, a), _put_list),
        cases,
    )
    assert_schema_matches_literal(suite, "bash_stop")


def test_bash_tasks_bytes_identical(tmp_path: Path) -> None:
    ws = tmp_path / "ws"
    ws.mkdir()
    base = full_suite(ws, owner=TASKS_OWNER)["bash_tasks"]
    suite = _suite(ws, wrap={"bash_tasks": lambda s: _norm(base.run(s))})
    cases: list[Case] = [
        ("no tasks", {}, []),
        ("unknown key", {"bogus": 1}, None),
    ]
    assert_tool_bytes_identical(
        suite, "bash_tasks", lambda a: _norm(_old_bash_tasks(TASKS_OWNER, a)), cases
    )
    _fresh_task(ws, TASKS_OWNER)
    _fresh_task(ws, TASKS_OWNER)
    assert_tool_bytes_identical(
        suite, "bash_tasks", lambda a: _norm(_old_bash_tasks(TASKS_OWNER, a)), cases
    )
    assert len(TABLE.tasks_of(TASKS_OWNER)) == 2
    assert_schema_matches_literal(suite, "bash_tasks")


# ── the Structs themselves ────────────────────────────────────────────────────────────────────────


def test_decode_builds_each_struct_by_field_order() -> None:
    assert positional(T.Add, [2, 3]) == T.Add(2, 3)
    assert positional(T.Mul, ["2", "3"]) == T.Mul("2", "3")  # type: ignore[arg-type]
    assert positional(T.WebFetch, ["http://x"]) == T.WebFetch("http://x")
    assert positional(T.EditFile, ["p", "s", "r"]) == T.EditFile("p", "s", "r", False)
    assert positional(T.EditFile, ["p", "s", "r", None]) == T.EditFile("p", "s", "r", False)
    assert positional(T.EditFile, ["p", "s", "r", "false"]) == T.EditFile("p", "s", "r", "false")  # type: ignore[arg-type]
    assert positional(T.WriteFile, ["p", "t"]) == T.WriteFile("p", "t")
    assert positional(T.Bash, ["c"]) == T.Bash("c", 120.0, False)
    assert positional(T.Bash, ["c", None, True]) == T.Bash("c", 120.0, True)
    assert positional(T.Bash, ["c", 0]) == T.Bash(
        "c", 0, False
    )  # unvalidated: the body owns the range
    assert positional(T.BashOutput, ["t"]) == T.BashOutput("t", 0, 0)
    assert positional(T.BashOutput, ["t", None, 7]) == T.BashOutput("t", 0, 7)
    assert positional(T.BashStop, ["t"]) == T.BashStop("t")
    assert positional(T.BashTasks, []) == T.BashTasks()
    assert T.Bash("c").timeout_s == T.BASH_DEFAULT_TIMEOUT_S


def test_kept_coercion_helpers_still_live_in_tools() -> None:
    assert _as_bool("false") is False and _as_bool("true") is True
    assert T.positive_int("3", "offset", 1) == 3
    assert _resolve(Path("/w"), "a") == Path("/w/a")


def test_underspecified_calls_are_stopped_before_any_body_runs(tmp_path: Path) -> None:
    """The loop's `required_params` check (`tool_loop/__init__.py`) answers a call with too few
    positional args before the body runs, so a missing required field never reaches a Struct."""
    suite = full_suite(tmp_path, owner=OWNER)
    underspecified = {
        "edit_file": {"path": "p", "search": "s"},
        "write_file": {"path": "p"},
        "bash_stop": {},
        "web_fetch": {},
        "add": {"a": 1},
        "mul": {},
    }
    for name, named in underspecified.items():
        kind, (_, args) = T.parse_tool_call(
            {"tool_calls": [{"function": {"name": name, "arguments": named}}]}, suite
        )
        assert kind == "tool", name
        if len(args) == 1 and isinstance(args[0], dict) and T.ARG_ERROR_KEY in args[0]:
            continue  # reported by the loop as an argument error
        assert T.required_params(name, suite)[len(args) :], name
