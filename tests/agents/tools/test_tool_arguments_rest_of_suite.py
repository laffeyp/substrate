# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Sprint 433: edit_file, write_file, bash, bash_output, bash_stop, bash_tasks, web_fetch, add and
mul read typed args Structs decoded from the UNCHANGED recorded positional list. For each, the
tables pin what the pre-seam list body produced: the recorded ToolCall.args, the ToolResult payload,
the error type and text; and arguments_schema(Struct) equals the tool's pre-437 schema literal entry
(tests/fixtures/tool_schemas_437.json). Bodies that write or start tasks run against a fresh fixture
per call and pin the resulting file tree as well as the return value."""

from __future__ import annotations

import json
import re
import shutil
import time
import urllib.parse
import urllib.request
from collections.abc import Callable
from pathlib import Path
from typing import Any, Final

import msgspec
import pytest
from substrate.agents.testing.tool_arguments import assert_schema_matches_literal, positional
from tests.support.tool_bytes import GOLDEN_SCHEMAS, at_root, mask_root, observe

from examples.tool_loop.calculator import CALCULATOR, Add, Mul
from substrate.agents.tools.file_tools import EditFile, Glob, Grep, ListDir, ReadFile, WriteFile
from substrate.agents.tools.image_tools import FetchUrlImage, ReadImage
from substrate.agents.tools.shell_tool import (
    BASH_DEFAULT_TIMEOUT_S,
    Bash,
    BashOutput,
    BashStop,
    BashTasks,
    bash,
)
from substrate.agents.tools.tool_arguments import (
    ARGUMENT_ERROR_KEY,
    parse_tool_call,
    required_parameters,
)
from substrate.agents.tools.background_tasks import TaskTable
from substrate.home import substrate_home
from substrate.agents.tools.tool import Tool, as_boolean, positive_integer, resolve_path
from substrate.agents.tools.web_tools import WEB_FETCH_MAX_BYTES, WebFetch
from substrate.agents.tools.suite import file_and_shell_suite
from substrate.tools import SUBSTRATE_LAUNCH_VARS

# ── fixtures ──────────────────────────────────────────────────────────────────────────────────────

# The table the suites under test share (card 446: the suite takes its table).
TASKS: Final[TaskTable] = TaskTable(substrate_home() / "bash")
OWNER: Final[str] = "test:tool_args_433"
TASKS_OWNER: Final[str] = "test:tool_args_433:tasks"  # bash_tasks lists a whole owner
_VOLATILE: Final[frozenset[str]] = frozenset(
    {"task_id", "pid", "stdout_file", "stderr_file", "background_task_id", "runtime_s"}
)


@pytest.fixture(autouse=True)
def _stop_tasks() -> Any:
    yield
    TASKS.stop_owner(OWNER, "test teardown")
    TASKS.stop_owner(TASKS_OWNER, "test teardown")


def _norm(value: Any) -> Any:
    """A task's id, pid, files and runtime differ between any two runs; every other key is
    compared."""
    if isinstance(value, str):
        return re.sub(r"bg_[0-9a-f]{8}", "bg_<n>", value)  # the id also appears in the stderr notes
    if isinstance(value, dict):
        return {k: ("<n>" if k in _VOLATILE else _norm(v)) for k, v in value.items()}
    if isinstance(value, list):
        return [_norm(v) for v in value]
    return value


_NOT_FOUND = re.compile(r"^(/bin/sh): (?:\d+: )?(\S+): (?:command )?not found$", re.MULTILINE)


def _one_shell(result: Any) -> Any:
    if isinstance(result, dict) and isinstance(result.get("stderr"), str):
        return {**result, "stderr": _NOT_FOUND.sub(r"\1: \2: not found", result["stderr"])}
    return result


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
    """Each call starts from the same file tree and reports the tree it left, with the return
    value."""

    def run(a: Any) -> Any:
        _fixture_ws(ws)
        result = call(a)
        return [result, _snapshot(ws)]

    return run


def _suite(ws: Path, *, wrap: dict[str, Callable[[Any], Any]] | None = None) -> dict[str, Tool]:
    suite = file_and_shell_suite(
        ws, owner=OWNER, tasks=TASKS, environment_exclusions=SUBSTRATE_LAUNCH_VARS
    )
    for name, wrapper in (wrap or {}).items():
        suite[name] = suite[name]._replace(run=wrapper)
    return suite


def _fresh_task(ws: Path, owner: str = OWNER) -> str:
    """A background task that has printed `hello` and is still running."""
    r = bash(
        ws, owner, TASKS, positional(Bash, ["echo hello; sleep 30", None, True])
    )  # the migrated body, only to start a task
    task = TASKS.get(owner, r["task_id"])
    end = time.monotonic() + 5
    while time.monotonic() < end and task.stdout_file.stat().st_size == 0:
        time.sleep(0.02)
    return str(r["task_id"])


# ── the nine tools, old vs new ────────────────────────────────────────────────────────────────────


def test_migrated_tools_carry_their_structs_and_no_other_tool_does() -> None:
    suite = file_and_shell_suite(
        Path("."), owner="test", tasks=TASKS, environment_exclusions=SUBSTRATE_LAUNCH_VARS
    )
    assert {n: t.args_type for n, t in suite.items() if t.args_type is not None} == {
        "read_file": ReadFile,
        "read_image": ReadImage,
        "fetch_url_image": FetchUrlImage,
        "list_dir": ListDir,
        "glob": Glob,
        "grep": Grep,
        "web_fetch": WebFetch,
        "edit_file": EditFile,
        "write_file": WriteFile,
        "bash": Bash,
        "bash_output": BashOutput,
        "bash_stop": BashStop,
        "bash_tasks": BashTasks,
    }
    assert CALCULATOR["add"].args_type is Add and CALCULATOR["mul"].args_type is Mul


_TABLES = json.loads(
    (
        Path(__file__).resolve().parents[2] / "fixtures" / "tool_args" / "rest_of_suite.json"
    ).read_text(encoding="utf-8")
)


def _pair(value: Any) -> tuple[Any, ...] | None:
    return None if value is None else tuple(value)


def _rows(key: str, **convert: Callable[[Any], Any]) -> list[tuple[Any, ...]]:
    return [
        tuple(convert[field](value) if field in convert else value for field, value in case.items())
        for case in _TABLES[key]
    ]


_EDIT_FILE_CASES = _rows("edit_file_cases", result=_pair)


@pytest.mark.parametrize(
    ("label", "named", "args", "result"), _EDIT_FILE_CASES, ids=[c[0] for c in _EDIT_FILE_CASES]
)
def test_edit_file_pinned(
    tmp_path: Path, label: str, named: dict[str, Any], args: list[Any], result: Any
) -> None:
    ws = tmp_path / "ws"
    suite = _suite(ws)
    suite["edit_file"] = suite["edit_file"]._replace(run=_stateful(ws, suite["edit_file"].run))
    assert mask_root(observe(suite, "edit_file", at_root(named, ws)), ws) == (args, result)


_WRITE_FILE_CASES = _rows("write_file_cases", result=_pair)


@pytest.mark.parametrize(
    ("label", "named", "args", "result"), _WRITE_FILE_CASES, ids=[c[0] for c in _WRITE_FILE_CASES]
)
def test_write_file_pinned(
    tmp_path: Path, label: str, named: dict[str, Any], args: list[Any], result: Any
) -> None:
    ws = tmp_path / "ws"
    suite = _suite(ws)
    suite["write_file"] = suite["write_file"]._replace(run=_stateful(ws, suite["write_file"].run))
    assert mask_root(observe(suite, "write_file", at_root(named, ws)), ws) == (args, result)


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


_BIG_PAGE = b"x" * (WEB_FETCH_MAX_BYTES + 100)


def _urlopen(req: Any, timeout: Any = None) -> _Page:
    url = req.full_url
    if "boom" in url:
        raise OSError("stubbed: connection refused")
    if "big" in url:
        return _Page(_BIG_PAGE, str(len(_BIG_PAGE)))
    if "badlen" in url:
        return _Page(b"body", "not-a-number")
    if "nolen" in url:
        return _Page(b"\xff\xfeno length", None)
    return _Page(b"hello " + url.encode(), str(6 + len(url)))


_WEB_FETCH_CASES = _rows("web_fetch_cases", result=_pair)


@pytest.mark.parametrize(
    ("label", "named", "args", "result"), _WEB_FETCH_CASES, ids=[c[0] for c in _WEB_FETCH_CASES]
)
def test_web_fetch_pinned(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    label: str,
    named: dict[str, Any],
    args: list[Any],
    result: Any,
) -> None:
    monkeypatch.setattr(urllib.request, "urlopen", _urlopen)
    assert observe(_suite(tmp_path), "web_fetch", named) == (args, result)


_ADD_CASES = _rows("add_cases", result=_pair)

_MUL_CASES = _rows("mul_cases", result=_pair)


@pytest.mark.parametrize(
    ("label", "named", "args", "result"), _ADD_CASES, ids=[c[0] for c in _ADD_CASES]
)
def test_add_pinned(label: str, named: dict[str, Any], args: list[Any], result: Any) -> None:
    assert observe(dict(CALCULATOR), "add", named) == (args, result)


@pytest.mark.parametrize(
    ("label", "named", "args", "result"), _MUL_CASES, ids=[c[0] for c in _MUL_CASES]
)
def test_mul_pinned(label: str, named: dict[str, Any], args: list[Any], result: Any) -> None:
    assert observe(dict(CALCULATOR), "mul", named) == (args, result)


_BASH_CASES = _rows("bash_cases", result=_pair)


@pytest.mark.parametrize(
    ("label", "named", "args", "result"), _BASH_CASES, ids=[c[0] for c in _BASH_CASES]
)
def test_bash_pinned(
    tmp_path: Path, label: str, named: dict[str, Any], args: list[Any], result: Any
) -> None:
    ws = tmp_path / "ws"
    ws.mkdir()
    base = file_and_shell_suite(
        ws, owner=OWNER, tasks=TASKS, environment_exclusions=SUBSTRATE_LAUNCH_VARS
    )["bash"]
    suite = _suite(ws, wrap={"bash": lambda s: _one_shell(_norm(base.run(s)))})
    assert mask_root(observe(suite, "bash", at_root(named, ws)), ws) == (args, result)


def test_bash_runs_in_the_workspace(tmp_path: Path) -> None:
    ws = tmp_path / "ws"
    ws.mkdir()
    observe(_suite(ws), "bash", {"cmd": "touch flag"})
    assert (ws / "flag").exists()


def _with_task(
    ws: Path, call: Callable[[Any], Any], put: Callable[[Any, str], Any]
) -> Callable[[Any], Any]:
    """Each call gets its own running task; the placeholder id `TID` becomes that task's id."""

    def run(a: Any) -> Any:
        tid = _fresh_task(ws)
        try:
            return _norm(call(put(a, tid)))
        finally:
            TASKS.stop_owner(OWNER, "case over")

    return run


def _put_struct(a: Any, tid: str) -> Any:
    return msgspec.structs.replace(a, task_id=tid) if a.task_id == "TID" else a


_BASH_OUTPUT_CASES = _rows("bash_output_cases", result=_pair)


@pytest.mark.parametrize(
    ("label", "named", "args", "result"),
    _BASH_OUTPUT_CASES,
    ids=[c[0] for c in _BASH_OUTPUT_CASES],
)
def test_bash_output_pinned(
    tmp_path: Path, label: str, named: dict[str, Any], args: list[Any], result: Any
) -> None:
    ws = tmp_path / "ws"
    ws.mkdir()
    new_tool = file_and_shell_suite(
        ws, owner=OWNER, tasks=TASKS, environment_exclusions=SUBSTRATE_LAUNCH_VARS
    )["bash_output"]
    suite = _suite(ws, wrap={"bash_output": _with_task(ws, new_tool.run, _put_struct)})
    assert mask_root(observe(suite, "bash_output", at_root(named, ws)), ws) == (args, result)


_BASH_STOP_CASES = _rows("bash_stop_cases", result=_pair)


@pytest.mark.parametrize(
    ("label", "named", "args", "result"), _BASH_STOP_CASES, ids=[c[0] for c in _BASH_STOP_CASES]
)
def test_bash_stop_pinned(
    tmp_path: Path, label: str, named: dict[str, Any], args: list[Any], result: Any
) -> None:
    ws = tmp_path / "ws"
    ws.mkdir()
    new_tool = file_and_shell_suite(
        ws, owner=OWNER, tasks=TASKS, environment_exclusions=SUBSTRATE_LAUNCH_VARS
    )["bash_stop"]
    suite = _suite(ws, wrap={"bash_stop": _with_task(ws, new_tool.run, _put_struct)})
    assert mask_root(observe(suite, "bash_stop", at_root(named, ws)), ws) == (args, result)


_BASH_TASKS_CASES = _rows("bash_tasks_cases", result=_pair)


@pytest.mark.parametrize(
    ("label", "named", "args", "started", "result"),
    _BASH_TASKS_CASES,
    ids=[c[0] for c in _BASH_TASKS_CASES],
)
def test_bash_tasks_pinned(
    tmp_path: Path, label: str, named: dict[str, Any], args: list[Any], started: int, result: Any
) -> None:
    ws = tmp_path / "ws"
    ws.mkdir()
    owner = f"{TASKS_OWNER}:{tmp_path.name}"
    base = file_and_shell_suite(
        ws, owner=owner, tasks=TASKS, environment_exclusions=SUBSTRATE_LAUNCH_VARS
    )["bash_tasks"]
    suite = _suite(ws, wrap={"bash_tasks": lambda s: _norm(base.run(s))})
    try:
        for _ in range(started):
            _fresh_task(ws, owner)
        assert observe(suite, "bash_tasks", named) == (args, result)
        assert len(TASKS.tasks_of(owner)) == started
    finally:
        TASKS.stop_owner(owner, "case over")


@pytest.mark.parametrize(
    "name",
    [
        "edit_file",
        "write_file",
        "web_fetch",
        "bash",
        "bash_output",
        "bash_stop",
        "bash_tasks",
    ],
)
def test_schema_matches_the_literal(tmp_path: Path, name: str) -> None:
    assert_schema_matches_literal(GOLDEN_SCHEMAS, _suite(tmp_path), name)


@pytest.mark.parametrize("name", ["add", "mul"])
def test_calculator_schema_matches_the_literal(name: str) -> None:
    assert_schema_matches_literal(GOLDEN_SCHEMAS, dict(CALCULATOR), name)


# ── the Structs themselves ────────────────────────────────────────────────────────────────────────


def test_decode_builds_each_struct_by_field_order() -> None:
    assert positional(Add, [2, 3]) == Add(2, 3)
    assert positional(Mul, ["2", "3"]) == Mul("2", "3")  # type: ignore[arg-type]
    assert positional(WebFetch, ["http://x"]) == WebFetch("http://x")
    assert positional(EditFile, ["p", "s", "r"]) == EditFile("p", "s", "r", False)
    assert positional(EditFile, ["p", "s", "r", None]) == EditFile("p", "s", "r", False)
    assert positional(EditFile, ["p", "s", "r", "false"]) == EditFile("p", "s", "r", "false")  # type: ignore[arg-type]
    assert positional(WriteFile, ["p", "t"]) == WriteFile("p", "t")
    assert positional(Bash, ["c"]) == Bash("c", 120.0, False)
    assert positional(Bash, ["c", None, True]) == Bash("c", 120.0, True)
    assert positional(Bash, ["c", 0]) == Bash("c", 0, False)  # unvalidated: the body owns the range
    assert positional(BashOutput, ["t"]) == BashOutput("t", 0, 0)
    assert positional(BashOutput, ["t", None, 7]) == BashOutput("t", 0, 7)
    assert positional(BashStop, ["t"]) == BashStop("t")
    assert positional(BashTasks, []) == BashTasks()
    assert Bash("c").timeout_s == BASH_DEFAULT_TIMEOUT_S


def test_kept_coercion_helpers_still_live_in_tools() -> None:
    assert as_boolean("false") is False and as_boolean("true") is True
    assert positive_integer("3", "offset", 1) == 3
    assert resolve_path(Path("/w"), "a") == Path("/w/a")


def test_underspecified_calls_are_stopped_before_any_body_runs(tmp_path: Path) -> None:
    """The loop's `required_parameters` check (`tool_loop/__init__.py`) answers a call with too few
    positional args before the body runs, so a missing required field never reaches a Struct."""
    suite = {
        **CALCULATOR,
        **file_and_shell_suite(
            tmp_path, owner=OWNER, tasks=TASKS, environment_exclusions=SUBSTRATE_LAUNCH_VARS
        ),
    }
    underspecified = {
        "edit_file": {"path": "p", "search": "s"},
        "write_file": {"path": "p"},
        "bash_stop": {},
        "web_fetch": {},
        "add": {"a": 1},
        "mul": {},
    }
    for name, named in underspecified.items():
        kind, (_, args) = parse_tool_call(
            {"tool_calls": [{"function": {"name": name, "arguments": named}}]}, suite
        )
        assert kind == "tool", name
        if len(args) == 1 and isinstance(args[0], dict) and ARGUMENT_ERROR_KEY in args[0]:
            continue  # reported by the loop as an argument error
        assert required_parameters(name, suite)[len(args) :], name
