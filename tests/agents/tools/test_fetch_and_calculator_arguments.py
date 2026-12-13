# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Sprint 433: edit_file, write_file, bash, bash_output, bash_stop, bash_tasks, web_fetch, add and
mul read typed args Structs decoded from the UNCHANGED recorded positional list. For each, the
tables pin what the pre-seam list body produced: the recorded ToolCall.args, the ToolResult payload,
the error type and text; and arguments_schema(Struct) equals the tool's pre-437 schema literal entry
(tests/fixtures/tool_schemas_437.json). Bodies that write or start tasks run against a fresh fixture
per call and pin the resulting file tree as well as the return value."""

from __future__ import annotations

import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any

import pytest
from substrate.agents.testing.tool_arguments import assert_schema_matches_literal
from tests.support.tool_bytes import GOLDEN_SCHEMAS
from substrate.agents.testing.tool_arguments import observe

from substrate.agents.testing.calculator import CALCULATOR
from substrate.agents.tools.web_tools import WEB_FETCH_MAX_BYTES

from tests.support.tool_argument_suite import file_and_shell_tools
from substrate.agents.testing.tool_argument_tables import pair, table_rows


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


TABLE_FOLDER = Path(__file__).resolve().parents[2] / "fixtures" / "tool_args"
_WEB_FETCH_CASES = table_rows(TABLE_FOLDER, "rest_of_suite", "web_fetch_cases", result=pair)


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
    assert observe(file_and_shell_tools(tmp_path), "web_fetch", named) == (args, result)


_ADD_CASES = table_rows(TABLE_FOLDER, "rest_of_suite", "add_cases", result=pair)

_MUL_CASES = table_rows(TABLE_FOLDER, "rest_of_suite", "mul_cases", result=pair)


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


@pytest.mark.parametrize("name", ["add", "mul"])
def test_calculator_schema_matches_the_literal(name: str) -> None:
    assert_schema_matches_literal(GOLDEN_SCHEMAS, dict(CALCULATOR), name)
