# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Sprint 433: edit_file, write_file, bash, bash_output, bash_stop, bash_tasks, web_fetch, add and mul
read typed args Structs decoded from the UNCHANGED recorded positional list. For each, the tables pin what
the pre-seam list body produced: the recorded ToolCall.args, the ToolResult payload, the error type and
text; and args_schema(Struct) equals the tool's pre-437 schema literal entry
(tests/fixtures/tool_schemas_437.json). Bodies that write or start tasks run against a fresh fixture per
call and pin the resulting file tree as well as the return value."""

from __future__ import annotations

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
from tests.support.tool_bytes import (
    assert_schema_matches_literal,
    at_root,
    mask_root,
    observe,
    positional,
)

from substrate.tools import tools as T
from substrate.tools.background import TaskTable
from substrate.tools.tools import (
    _WEB_FETCH_MAX_BYTES,
    Tool,
    _as_bool,
    _resolve,
    full_suite,
)

# ── fixtures ──────────────────────────────────────────────────────────────────────────────────────

# The table the suites under test share (card 446: the suite takes its table).
TASKS: Final[TaskTable] = TaskTable()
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
    suite = full_suite(ws, owner=OWNER, tasks=TASKS)
    for name, wrapper in (wrap or {}).items():
        suite[name] = suite[name]._replace(run=wrapper)
    return suite


def _fresh_task(ws: Path, owner: str = OWNER) -> str:
    """A background task that has printed `hello` and is still running."""
    r = T._bash(
        ws, owner, TASKS, positional(T.Bash, ["echo hello; sleep 30", None, True])
    )  # the migrated body, only to start a task
    task = TASKS.get(owner, r["task_id"])
    end = time.monotonic() + 5
    while time.monotonic() < end and task.stdout_file.stat().st_size == 0:
        time.sleep(0.02)
    return str(r["task_id"])


# ── the nine tools, old vs new ────────────────────────────────────────────────────────────────────


def test_migrated_tools_carry_their_structs_and_no_other_tool_does() -> None:
    suite = full_suite(".", tasks=TASKS)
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


_EDIT_FILE_CASES = [
    (
        "unique",
        {"path": "uniq.py", "search": "beta", "replace": "BETA"},
        ["uniq.py", "beta", "BETA"],
        (
            "ok",
            [
                "edited <root>/uniq.py (1 replacement)",
                {"code.py": "old = 1\nold = old + old\n", "uniq.py": "alpha\nBETA\n"},
            ],
        ),
    ),
    (
        "absolute path",
        {"path": "<root>/uniq.py", "search": "alpha", "replace": "A"},
        ["<root>/uniq.py", "alpha", "A"],
        (
            "ok",
            [
                "edited <root>/uniq.py (1 replacement)",
                {"code.py": "old = 1\nold = old + old\n", "uniq.py": "A\nbeta\n"},
            ],
        ),
    ),
    (
        "not found",
        {"path": "uniq.py", "search": "zzz", "replace": "q"},
        ["uniq.py", "zzz", "q"],
        ("ValueError", "edit_file: search text not found in <root>/uniq.py"),
    ),
    (
        "non-unique default",
        {"path": "code.py", "search": "old", "replace": "new"},
        ["code.py", "old", "new"],
        (
            "ValueError",
            "edit_file: search text is not unique in <root>/code.py (4 occurrences) — add surrounding context to match one place, or pass replace_all=true to change every occurrence",
        ),
    ),
    (
        "replace_all true",
        {"path": "code.py", "search": "old", "replace": "new", "replace_all": True},
        ["code.py", "old", "new", True],
        (
            "ok",
            [
                "edited <root>/code.py (4 replacements)",
                {"code.py": "new = 1\nnew = new + new\n", "uniq.py": "alpha\nbeta\n"},
            ],
        ),
    ),
    (
        "replace_all 'true'",
        {"path": "code.py", "search": "old", "replace": "new", "replace_all": "true"},
        ["code.py", "old", "new", "true"],
        (
            "ok",
            [
                "edited <root>/code.py (4 replacements)",
                {"code.py": "new = 1\nnew = new + new\n", "uniq.py": "alpha\nbeta\n"},
            ],
        ),
    ),
    (
        "replace_all 'false'",
        {"path": "code.py", "search": "old", "replace": "new", "replace_all": "false"},
        ["code.py", "old", "new", "false"],
        (
            "ValueError",
            "edit_file: search text is not unique in <root>/code.py (4 occurrences) — add surrounding context to match one place, or pass replace_all=true to change every occurrence",
        ),
    ),
    (
        "replace_all 'False'",
        {"path": "code.py", "search": "old", "replace": "new", "replace_all": "False"},
        ["code.py", "old", "new", "False"],
        (
            "ValueError",
            "edit_file: search text is not unique in <root>/code.py (4 occurrences) — add surrounding context to match one place, or pass replace_all=true to change every occurrence",
        ),
    ),
    (
        "replace_all '0'",
        {"path": "code.py", "search": "old", "replace": "new", "replace_all": "0"},
        ["code.py", "old", "new", "0"],
        (
            "ValueError",
            "edit_file: search text is not unique in <root>/code.py (4 occurrences) — add surrounding context to match one place, or pass replace_all=true to change every occurrence",
        ),
    ),
    (
        "replace_all 'no'",
        {"path": "code.py", "search": "old", "replace": "new", "replace_all": "no"},
        ["code.py", "old", "new", "no"],
        (
            "ValueError",
            "edit_file: search text is not unique in <root>/code.py (4 occurrences) — add surrounding context to match one place, or pass replace_all=true to change every occurrence",
        ),
    ),
    (
        "replace_all ''",
        {"path": "code.py", "search": "old", "replace": "new", "replace_all": ""},
        ["code.py", "old", "new", ""],
        (
            "ValueError",
            "edit_file: search text is not unique in <root>/code.py (4 occurrences) — add surrounding context to match one place, or pass replace_all=true to change every occurrence",
        ),
    ),
    (
        "replace_all 'off'",
        {"path": "code.py", "search": "old", "replace": "new", "replace_all": "off"},
        ["code.py", "old", "new", "off"],
        (
            "ValueError",
            "edit_file: search text is not unique in <root>/code.py (4 occurrences) — add surrounding context to match one place, or pass replace_all=true to change every occurrence",
        ),
    ),
    (
        "replace_all ' NO '",
        {"path": "code.py", "search": "old", "replace": "new", "replace_all": " NO "},
        ["code.py", "old", "new", " NO "],
        (
            "ValueError",
            "edit_file: search text is not unique in <root>/code.py (4 occurrences) — add surrounding context to match one place, or pass replace_all=true to change every occurrence",
        ),
    ),
    (
        "replace_all false",
        {"path": "code.py", "search": "old", "replace": "new", "replace_all": False},
        ["code.py", "old", "new", False],
        (
            "ValueError",
            "edit_file: search text is not unique in <root>/code.py (4 occurrences) — add surrounding context to match one place, or pass replace_all=true to change every occurrence",
        ),
    ),
    (
        "replace_all 0",
        {"path": "code.py", "search": "old", "replace": "new", "replace_all": 0},
        ["code.py", "old", "new", 0],
        (
            "ValueError",
            "edit_file: search text is not unique in <root>/code.py (4 occurrences) — add surrounding context to match one place, or pass replace_all=true to change every occurrence",
        ),
    ),
    (
        "replace_all 1",
        {"path": "code.py", "search": "old", "replace": "new", "replace_all": 1},
        ["code.py", "old", "new", 1],
        (
            "ok",
            [
                "edited <root>/code.py (4 replacements)",
                {"code.py": "new = 1\nnew = new + new\n", "uniq.py": "alpha\nbeta\n"},
            ],
        ),
    ),
    (
        "replace_all null",
        {"path": "code.py", "search": "old", "replace": "new", "replace_all": None},
        ["code.py", "old", "new", None],
        (
            "ValueError",
            "edit_file: search text is not unique in <root>/code.py (4 occurrences) — add surrounding context to match one place, or pass replace_all=true to change every occurrence",
        ),
    ),
    (
        "replace_all on a unique match",
        {"path": "uniq.py", "search": "alpha", "replace": "z", "replace_all": "true"},
        ["uniq.py", "alpha", "z", "true"],
        (
            "ok",
            [
                "edited <root>/uniq.py (1 replacement)",
                {"code.py": "old = 1\nold = old + old\n", "uniq.py": "z\nbeta\n"},
            ],
        ),
    ),
    (
        "missing file",
        {"path": "nope.py", "search": "a", "replace": "b"},
        ["nope.py", "a", "b"],
        ("FileNotFoundError", "[Errno 2] No such file or directory: '<root>/nope.py'"),
    ),
    (
        "path is a dir",
        {"path": "dir", "search": "a", "replace": "b"},
        ["dir", "a", "b"],
        ("IsADirectoryError", "[Errno 21] Is a directory: '<root>/dir'"),
    ),
    (
        "empty search",
        {"path": "uniq.py", "search": "", "replace": "b"},
        ["uniq.py", "", "b"],
        (
            "ValueError",
            "edit_file: search text is not unique in <root>/uniq.py (12 occurrences) — add surrounding context to match one place, or pass replace_all=true to change every occurrence",
        ),
    ),
    (
        "empty replace",
        {"path": "uniq.py", "search": "beta", "replace": ""},
        ["uniq.py", "beta", ""],
        (
            "ok",
            [
                "edited <root>/uniq.py (1 replacement)",
                {"code.py": "old = 1\nold = old + old\n", "uniq.py": "alpha\n\n"},
            ],
        ),
    ),
    (
        "search not str",
        {"path": "code.py", "search": 1, "replace": "z"},
        ["code.py", 1, "z"],
        (
            "ok",
            [
                "edited <root>/code.py (1 replacement)",
                {"code.py": "old = z\nold = old + old\n", "uniq.py": "alpha\nbeta\n"},
            ],
        ),
    ),
    (
        "replace not str",
        {"path": "uniq.py", "search": "beta", "replace": 5},
        ["uniq.py", "beta", 5],
        (
            "ok",
            [
                "edited <root>/uniq.py (1 replacement)",
                {"code.py": "old = 1\nold = old + old\n", "uniq.py": "alpha\n5\n"},
            ],
        ),
    ),
    (
        "path null",
        {"path": None, "search": "a", "replace": "b"},
        [None, "a", "b"],
        ("FileNotFoundError", "[Errno 2] No such file or directory: '<root>/None'"),
    ),
    (
        "unknown key",
        {"path": "uniq.py", "search": "beta", "replace": "x", "bogus": 1},
        [
            {
                "__arg_error__": "edit_file: unknown argument(s) ['bogus']; it takes path, search, replace, replace_all"
            }
        ],
        None,
    ),
]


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


_WRITE_FILE_CASES = [
    (
        "new file",
        {"path": "n.txt", "text": "hello"},
        ["n.txt", "hello"],
        (
            "ok",
            [
                "wrote 5 bytes to <root>/n.txt",
                {
                    "code.py": "old = 1\nold = old + old\n",
                    "n.txt": "hello",
                    "uniq.py": "alpha\nbeta\n",
                },
            ],
        ),
    ),
    (
        "nested path",
        {"path": "a/b/c.txt", "text": "x"},
        ["a/b/c.txt", "x"],
        (
            "ok",
            [
                "wrote 1 bytes to <root>/a/b/c.txt",
                {
                    "a/b/c.txt": "x",
                    "code.py": "old = 1\nold = old + old\n",
                    "uniq.py": "alpha\nbeta\n",
                },
            ],
        ),
    ),
    (
        "overwrite",
        {"path": "uniq.py", "text": "replaced"},
        ["uniq.py", "replaced"],
        (
            "ok",
            [
                "wrote 8 bytes to <root>/uniq.py",
                {"code.py": "old = 1\nold = old + old\n", "uniq.py": "replaced"},
            ],
        ),
    ),
    (
        "absolute",
        {"path": "<root>/abs.txt", "text": "abs"},
        ["<root>/abs.txt", "abs"],
        (
            "ok",
            [
                "wrote 3 bytes to <root>/abs.txt",
                {
                    "abs.txt": "abs",
                    "code.py": "old = 1\nold = old + old\n",
                    "uniq.py": "alpha\nbeta\n",
                },
            ],
        ),
    ),
    (
        "empty text",
        {"path": "e.txt", "text": ""},
        ["e.txt", ""],
        (
            "ok",
            [
                "wrote 0 bytes to <root>/e.txt",
                {"code.py": "old = 1\nold = old + old\n", "e.txt": "", "uniq.py": "alpha\nbeta\n"},
            ],
        ),
    ),
    (
        "multibyte text",
        {"path": "u.txt", "text": "café ☃"},
        ["u.txt", "café ☃"],
        (
            "ok",
            [
                "wrote 6 bytes to <root>/u.txt",
                {
                    "code.py": "old = 1\nold = old + old\n",
                    "u.txt": "café ☃",
                    "uniq.py": "alpha\nbeta\n",
                },
            ],
        ),
    ),
    (
        "text not str",
        {"path": "i.txt", "text": 12345},
        ["i.txt", 12345],
        (
            "ok",
            [
                "wrote 5 bytes to <root>/i.txt",
                {
                    "code.py": "old = 1\nold = old + old\n",
                    "i.txt": "12345",
                    "uniq.py": "alpha\nbeta\n",
                },
            ],
        ),
    ),
    (
        "text null",
        {"path": "z.txt", "text": None},
        ["z.txt", None],
        (
            "ok",
            [
                "wrote 4 bytes to <root>/z.txt",
                {
                    "code.py": "old = 1\nold = old + old\n",
                    "uniq.py": "alpha\nbeta\n",
                    "z.txt": "None",
                },
            ],
        ),
    ),
    (
        "path is a dir",
        {"path": "dir", "text": "x"},
        ["dir", "x"],
        ("IsADirectoryError", "[Errno 21] Is a directory: '<root>/dir'"),
    ),
    (
        "path null",
        {"path": None, "text": "x"},
        [None, "x"],
        (
            "ok",
            [
                "wrote 1 bytes to <root>/None",
                {"None": "x", "code.py": "old = 1\nold = old + old\n", "uniq.py": "alpha\nbeta\n"},
            ],
        ),
    ),
    (
        "unknown key",
        {"path": "k.txt", "text": "x", "bogus": 1},
        [{"__arg_error__": "write_file: unknown argument(s) ['bogus']; it takes path, text"}],
        None,
    ),
]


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


_BIG_PAGE = b"x" * (_WEB_FETCH_MAX_BYTES + 100)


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


_WEB_FETCH_CASES = [
    (
        "http",
        {"url": "http://example.invalid/a"},
        ["http://example.invalid/a"],
        ("ok", "hello http://example.invalid/a"),
    ),
    (
        "https",
        {"url": "https://example.invalid/a?q=1"},
        ["https://example.invalid/a?q=1"],
        ("ok", "hello https://example.invalid/a?q=1"),
    ),
    (
        "over the cap",
        {"url": "http://example.invalid/big"},
        ["http://example.invalid/big"],
        ("ok", "x" * 48000 + "\n… [page is 48100 bytes; web_fetch returns the first 48000]"),
    ),
    (
        "bad content-length",
        {"url": "http://example.invalid/badlen"},
        ["http://example.invalid/badlen"],
        ("ok", "body"),
    ),
    (
        "no content-length, bad utf-8",
        {"url": "http://example.invalid/nolen"},
        ["http://example.invalid/nolen"],
        ("ok", "��no length"),
    ),
    (
        "connection error",
        {"url": "http://example.invalid/boom"},
        ["http://example.invalid/boom"],
        ("OSError", "stubbed: connection refused"),
    ),
    (
        "file scheme",
        {"url": "file:///etc/passwd"},
        ["file:///etc/passwd"],
        ("ValueError", "web_fetch takes an http(s) URL, not 'file:///etc/passwd'"),
    ),
    (
        "ftp scheme",
        {"url": "ftp://x/y"},
        ["ftp://x/y"],
        ("ValueError", "web_fetch takes an http(s) URL, not 'ftp://x/y'"),
    ),
    (
        "bare word",
        {"url": "example"},
        ["example"],
        ("ValueError", "web_fetch takes an http(s) URL, not 'example'"),
    ),
    ("url not str", {"url": 5}, [5], ("ValueError", "web_fetch takes an http(s) URL, not '5'")),
    (
        "url null",
        {"url": None},
        [None],
        ("ValueError", "web_fetch takes an http(s) URL, not 'None'"),
    ),
    (
        "unknown key",
        {"url": "http://example.invalid/a", "bogus": 1},
        [{"__arg_error__": "web_fetch: unknown argument(s) ['bogus']; it takes url"}],
        None,
    ),
]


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


_ADD_CASES = [
    ("ints", {"a": 2, "b": 3}, [2, 3], ("ok", 5)),
    ("negative", {"a": -4, "b": 9}, [-4, 9], ("ok", 5)),
    (
        "big",
        {"a": 100000000000000000000, "b": 100000000000000000000},
        [100000000000000000000, 100000000000000000000],
        ("ok", 200000000000000000000),
    ),
    ("numeric strings", {"a": "7", "b": "6"}, ["7", "6"], ("ok", 13)),
    ("floats truncate", {"a": 2.9, "b": 3.9}, [2.9, 3.9], ("ok", 5)),
    ("bool", {"a": True, "b": 2}, [True, 2], ("ok", 3)),
    (
        "not numeric",
        {"a": "x", "b": 1},
        ["x", 1],
        ("ValueError", "invalid literal for int() with base 10: 'x'"),
    ),
    (
        "float string",
        {"a": "2.5", "b": 1},
        ["2.5", 1],
        ("ValueError", "invalid literal for int() with base 10: '2.5'"),
    ),
    (
        "null a",
        {"a": None, "b": 1},
        [None, 1],
        (
            "TypeError",
            "int() argument must be a string, a bytes-like object or a real number, not 'NoneType'",
        ),
    ),
    (
        "null b",
        {"a": 1, "b": None},
        [1, None],
        (
            "TypeError",
            "int() argument must be a string, a bytes-like object or a real number, not 'NoneType'",
        ),
    ),
    (
        "unknown key",
        {"a": 1, "b": 2, "c": 3},
        [{"__arg_error__": "add: unknown argument(s) ['c']; it takes a, b"}],
        None,
    ),
]

_MUL_CASES = [
    ("ints", {"a": 2, "b": 3}, [2, 3], ("ok", 6)),
    ("negative", {"a": -4, "b": 9}, [-4, 9], ("ok", -36)),
    (
        "big",
        {"a": 100000000000000000000, "b": 100000000000000000000},
        [100000000000000000000, 100000000000000000000],
        ("ok", 10000000000000000000000000000000000000000),
    ),
    ("numeric strings", {"a": "7", "b": "6"}, ["7", "6"], ("ok", 42)),
    ("floats truncate", {"a": 2.9, "b": 3.9}, [2.9, 3.9], ("ok", 6)),
    ("bool", {"a": True, "b": 2}, [True, 2], ("ok", 2)),
    (
        "not numeric",
        {"a": "x", "b": 1},
        ["x", 1],
        ("ValueError", "invalid literal for int() with base 10: 'x'"),
    ),
    (
        "float string",
        {"a": "2.5", "b": 1},
        ["2.5", 1],
        ("ValueError", "invalid literal for int() with base 10: '2.5'"),
    ),
    (
        "null a",
        {"a": None, "b": 1},
        [None, 1],
        (
            "TypeError",
            "int() argument must be a string, a bytes-like object or a real number, not 'NoneType'",
        ),
    ),
    (
        "null b",
        {"a": 1, "b": None},
        [1, None],
        (
            "TypeError",
            "int() argument must be a string, a bytes-like object or a real number, not 'NoneType'",
        ),
    ),
    (
        "unknown key",
        {"a": 1, "b": 2, "c": 3},
        [{"__arg_error__": "mul: unknown argument(s) ['c']; it takes a, b"}],
        None,
    ),
]


@pytest.mark.parametrize(
    ("label", "named", "args", "result"), _ADD_CASES, ids=[c[0] for c in _ADD_CASES]
)
def test_add_pinned(label: str, named: dict[str, Any], args: list[Any], result: Any) -> None:
    assert observe(dict(T.CALCULATOR), "add", named) == (args, result)


@pytest.mark.parametrize(
    ("label", "named", "args", "result"), _MUL_CASES, ids=[c[0] for c in _MUL_CASES]
)
def test_mul_pinned(label: str, named: dict[str, Any], args: list[Any], result: Any) -> None:
    assert observe(dict(T.CALCULATOR), "mul", named) == (args, result)


_BASH_CASES = [
    ("echo", {"cmd": "echo hi"}, ["echo hi"], ("ok", {"exit": 0, "stdout": "hi\n", "stderr": ""})),
    (
        "exit code",
        {"cmd": "echo out; echo err 1>&2; exit 3"},
        ["echo out; echo err 1>&2; exit 3"],
        ("ok", {"exit": 3, "stdout": "out\n", "stderr": "err\n"}),
    ),
    (
        "runs in the workspace",
        {"cmd": "pwd; touch flag"},
        ["pwd; touch flag"],
        ("ok", {"exit": 0, "stdout": "<root>\n", "stderr": ""}),
    ),
    (
        "cmd not str",
        {"cmd": 5},
        [5],
        ("ok", {"exit": 127, "stdout": "", "stderr": "/bin/sh: 5: command not found\n"}),
    ),
    (
        "cmd missing, gap-filled",
        {"timeout_s": 5},
        [None, 5],
        ("ok", {"exit": 127, "stdout": "", "stderr": "/bin/sh: None: command not found\n"}),
    ),
    (
        "timeout number",
        {"cmd": "echo t", "timeout_s": 5},
        ["echo t", 5],
        ("ok", {"exit": 0, "stdout": "t\n", "stderr": ""}),
    ),
    (
        "timeout string",
        {"cmd": "echo t", "timeout_s": "5"},
        ["echo t", "5"],
        ("ok", {"exit": 0, "stdout": "t\n", "stderr": ""}),
    ),
    (
        "timeout float",
        {"cmd": "echo t", "timeout_s": 2.5},
        ["echo t", 2.5],
        ("ok", {"exit": 0, "stdout": "t\n", "stderr": ""}),
    ),
    (
        "timeout null",
        {"cmd": "echo t", "timeout_s": None},
        ["echo t", None],
        ("ok", {"exit": 0, "stdout": "t\n", "stderr": ""}),
    ),
    (
        "timeout zero",
        {"cmd": "echo t", "timeout_s": 0},
        ["echo t", 0],
        ("ValueError", "bash: timeout_s must be in (0, 600], got 0"),
    ),
    (
        "timeout negative",
        {"cmd": "echo t", "timeout_s": -1},
        ["echo t", -1],
        ("ValueError", "bash: timeout_s must be in (0, 600], got -1"),
    ),
    (
        "timeout over max",
        {"cmd": "echo t", "timeout_s": 601.0},
        ["echo t", 601.0],
        ("ValueError", "bash: timeout_s must be in (0, 600], got 601.0"),
    ),
    (
        "timeout at max",
        {"cmd": "echo t", "timeout_s": 600.0},
        ["echo t", 600.0],
        ("ok", {"exit": 0, "stdout": "t\n", "stderr": ""}),
    ),
    (
        "timeout not a number",
        {"cmd": "echo t", "timeout_s": "soon"},
        ["echo t", "soon"],
        ("ValueError", "could not convert string to float: 'soon'"),
    ),
    (
        "timed out sleep",
        {"cmd": "sleep 30", "timeout_s": 0.3},
        ["sleep 30", 0.3],
        (
            "ok",
            {
                "exit": -9,
                "stdout": "",
                "timed_out": True,
                "stderr": "\n[bash: killed after 0.3 s, with every process it started; pass a larger timeout_s (max 600) or run_in_background=true]",
            },
        ),
    ),
    (
        "moved to background",
        {"cmd": "echo started; python3 -c 'import time; time.sleep(30)'", "timeout_s": 0.4},
        ["echo started; python3 -c 'import time; time.sleep(30)'", 0.4],
        (
            "ok",
            {
                "exit": None,
                "stdout": "started\n",
                "moved_to_background": True,
                "task_id": "<n>",
                "stderr": "\n[bash: still running after 0.4 s; moved to the background as bg_<n>. Read it with bash_output, stop it with bash_stop]",
            },
        ),
    ),
    (
        "shell exits, child lives",
        {"cmd": "sleep 30 & echo up"},
        ["sleep 30 & echo up"],
        (
            "ok",
            {
                "exit": 0,
                "stdout": "up\n",
                "background_task_id": "<n>",
                "stderr": "\n[bash: the shell exited but processes it started are still running, now background task bg_<n>. Read them with bash_output, stop them with bash_stop]",
            },
        ),
    ),
    (
        "background true",
        {"cmd": "sleep 30", "run_in_background": True},
        ["sleep 30", None, True],
        (
            "ok",
            {
                "task_id": "<n>",
                "status": "running",
                "pid": "<n>",
                "stdout_file": "<n>",
                "stderr_file": "<n>",
            },
        ),
    ),
    (
        "background 'true'",
        {"cmd": "sleep 30", "run_in_background": "true"},
        ["sleep 30", None, "true"],
        (
            "ok",
            {
                "task_id": "<n>",
                "status": "running",
                "pid": "<n>",
                "stdout_file": "<n>",
                "stderr_file": "<n>",
            },
        ),
    ),
    (
        "background 'false'",
        {"cmd": "echo fg", "run_in_background": "false"},
        ["echo fg", None, "false"],
        ("ok", {"exit": 0, "stdout": "fg\n", "stderr": ""}),
    ),
    (
        "background 'no'",
        {"cmd": "echo fg", "run_in_background": "no"},
        ["echo fg", None, "no"],
        ("ok", {"exit": 0, "stdout": "fg\n", "stderr": ""}),
    ),
    (
        "background false",
        {"cmd": "echo fg", "run_in_background": False},
        ["echo fg", None, False],
        ("ok", {"exit": 0, "stdout": "fg\n", "stderr": ""}),
    ),
    (
        "background null",
        {"cmd": "echo fg", "run_in_background": None},
        ["echo fg", None, None],
        ("ok", {"exit": 0, "stdout": "fg\n", "stderr": ""}),
    ),
    (
        "timeout + background",
        {"cmd": "sleep 30", "timeout_s": 5, "run_in_background": True},
        ["sleep 30", 5, True],
        (
            "ok",
            {
                "task_id": "<n>",
                "status": "running",
                "pid": "<n>",
                "stdout_file": "<n>",
                "stderr_file": "<n>",
            },
        ),
    ),
    (
        "unknown key",
        {"cmd": "echo hi", "bogus": 1},
        [
            {
                "__arg_error__": "bash: unknown argument(s) ['bogus']; it takes cmd, timeout_s, run_in_background"
            }
        ],
        None,
    ),
]


@pytest.mark.parametrize(
    ("label", "named", "args", "result"), _BASH_CASES, ids=[c[0] for c in _BASH_CASES]
)
def test_bash_pinned(
    tmp_path: Path, label: str, named: dict[str, Any], args: list[Any], result: Any
) -> None:
    ws = tmp_path / "ws"
    ws.mkdir()
    base = full_suite(ws, owner=OWNER, tasks=TASKS)["bash"]
    suite = _suite(ws, wrap={"bash": lambda s: _norm(base.run(s))})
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


_BASH_OUTPUT_CASES = [
    (
        "task only",
        {"task_id": "TID"},
        ["TID"],
        (
            "ok",
            {
                "task_id": "<n>",
                "status": "running",
                "exit": None,
                "stopped_because": None,
                "runtime_s": "<n>",
                "stdout": "hello\n",
                "stderr": "",
                "next_offset": 6,
                "next_err_offset": 0,
            },
        ),
    ),
    (
        "offset",
        {"task_id": "TID", "offset": 3},
        ["TID", 3],
        (
            "ok",
            {
                "task_id": "<n>",
                "status": "running",
                "exit": None,
                "stopped_because": None,
                "runtime_s": "<n>",
                "stdout": "lo\n",
                "stderr": "",
                "next_offset": 6,
                "next_err_offset": 0,
            },
        ),
    ),
    (
        "both offsets",
        {"task_id": "TID", "offset": 2, "err_offset": 1},
        ["TID", 2, 1],
        (
            "ok",
            {
                "task_id": "<n>",
                "status": "running",
                "exit": None,
                "stopped_because": None,
                "runtime_s": "<n>",
                "stdout": "llo\n",
                "stderr": "",
                "next_offset": 6,
                "next_err_offset": 1,
            },
        ),
    ),
    (
        "offset null via gap",
        {"task_id": "TID", "offset": None, "err_offset": 0},
        ["TID", None, 0],
        (
            "ok",
            {
                "task_id": "<n>",
                "status": "running",
                "exit": None,
                "stopped_because": None,
                "runtime_s": "<n>",
                "stdout": "hello\n",
                "stderr": "",
                "next_offset": 6,
                "next_err_offset": 0,
            },
        ),
    ),
    (
        "offset string",
        {"task_id": "TID", "offset": "4"},
        ["TID", "4"],
        (
            "ok",
            {
                "task_id": "<n>",
                "status": "running",
                "exit": None,
                "stopped_because": None,
                "runtime_s": "<n>",
                "stdout": "o\n",
                "stderr": "",
                "next_offset": 6,
                "next_err_offset": 0,
            },
        ),
    ),
    (
        "offset past the end",
        {"task_id": "TID", "offset": 9999},
        ["TID", 9999],
        (
            "ok",
            {
                "task_id": "<n>",
                "status": "running",
                "exit": None,
                "stopped_because": None,
                "runtime_s": "<n>",
                "stdout": "",
                "stderr": "",
                "next_offset": 9999,
                "next_err_offset": 0,
            },
        ),
    ),
    (
        "offset negative",
        {"task_id": "TID", "offset": -1},
        ["TID", -1],
        ("ValueError", "bash_output: offset must be >= 0, got -1"),
    ),
    (
        "err_offset negative",
        {"task_id": "TID", "offset": 0, "err_offset": -2},
        ["TID", 0, -2],
        ("ValueError", "bash_output: err_offset must be >= 0, got -2"),
    ),
    (
        "offset not a number",
        {"task_id": "TID", "offset": "x"},
        ["TID", "x"],
        ("ValueError", "invalid literal for int() with base 10: 'x'"),
    ),
    (
        "task_id gap-filled",
        {"offset": 1},
        [None, 1],
        ("KeyError", "\"no background task 'None' in this session\""),
    ),
    (
        "unknown task",
        {"task_id": "bg_nope"},
        ["bg_nope"],
        ("KeyError", "\"no background task 'bg_nope' in this session\""),
    ),
    (
        "task_id not str",
        {"task_id": 5},
        [5],
        ("KeyError", "\"no background task '5' in this session\""),
    ),
    (
        "unknown key",
        {"task_id": "TID", "bogus": 1},
        [
            {
                "__arg_error__": "bash_output: unknown argument(s) ['bogus']; it takes task_id, offset, err_offset"
            }
        ],
        None,
    ),
]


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
    new_tool = full_suite(ws, owner=OWNER, tasks=TASKS)["bash_output"]
    suite = _suite(ws, wrap={"bash_output": _with_task(ws, new_tool.run, _put_struct)})
    assert mask_root(observe(suite, "bash_output", at_root(named, ws)), ws) == (args, result)


_BASH_STOP_CASES = [
    (
        "running task",
        {"task_id": "TID"},
        ["TID"],
        (
            "ok",
            {
                "task_id": "<n>",
                "command": "echo hello; sleep 30",
                "status": "stopped",
                "exit": None,
                "stopped_because": "stopped with bash_stop",
                "pid": "<n>",
                "runtime_s": "<n>",
                "stdout_file": "<n>",
                "stderr_file": "<n>",
            },
        ),
    ),
    (
        "unknown task",
        {"task_id": "bg_nope"},
        ["bg_nope"],
        ("KeyError", "\"no background task 'bg_nope' in this session\""),
    ),
    (
        "task_id not str",
        {"task_id": 5},
        [5],
        ("KeyError", "\"no background task '5' in this session\""),
    ),
    (
        "task_id null",
        {"task_id": None},
        [None],
        ("KeyError", "\"no background task 'None' in this session\""),
    ),
    (
        "unknown key",
        {"task_id": "TID", "bogus": 1},
        [{"__arg_error__": "bash_stop: unknown argument(s) ['bogus']; it takes task_id"}],
        None,
    ),
]


@pytest.mark.parametrize(
    ("label", "named", "args", "result"), _BASH_STOP_CASES, ids=[c[0] for c in _BASH_STOP_CASES]
)
def test_bash_stop_pinned(
    tmp_path: Path, label: str, named: dict[str, Any], args: list[Any], result: Any
) -> None:
    ws = tmp_path / "ws"
    ws.mkdir()
    new_tool = full_suite(ws, owner=OWNER, tasks=TASKS)["bash_stop"]
    suite = _suite(ws, wrap={"bash_stop": _with_task(ws, new_tool.run, _put_struct)})
    assert mask_root(observe(suite, "bash_stop", at_root(named, ws)), ws) == (args, result)


_RUNNING_TASK = {
    "task_id": "<n>",
    "command": "echo hello; sleep 30",
    "status": "running",
    "exit": None,
    "stopped_because": None,
    "pid": "<n>",
    "runtime_s": "<n>",
    "stdout_file": "<n>",
    "stderr_file": "<n>",
}

_BASH_TASKS_CASES = [
    ("no tasks", {}, [], 0, ("ok", [])),
    ("no tasks ignores an unknown key", {"bogus": 1}, [], 0, ("ok", [])),
    ("two tasks", {}, [], 2, ("ok", [_RUNNING_TASK, _RUNNING_TASK])),
    (
        "two tasks ignores an unknown key",
        {"bogus": 1},
        [],
        2,
        ("ok", [_RUNNING_TASK, _RUNNING_TASK]),
    ),
]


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
    base = full_suite(ws, owner=owner, tasks=TASKS)["bash_tasks"]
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
    assert_schema_matches_literal(_suite(tmp_path), name)


@pytest.mark.parametrize("name", ["add", "mul"])
def test_calculator_schema_matches_the_literal(name: str) -> None:
    assert_schema_matches_literal(dict(T.CALCULATOR), name)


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
    suite = full_suite(tmp_path, owner=OWNER, tasks=TASKS)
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
