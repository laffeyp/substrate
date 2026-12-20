# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the recorded calls of web_fetch, add and mul, and the calculator's schemas."""

from __future__ import annotations

import io
import urllib.request
from email.message import Message
from pathlib import Path
from typing import Any
from urllib.response import addinfourl

import pytest

from substrate.testing_support.tool_argument_tables import pair, table_rows
from substrate.testing_support.tool_arguments import assert_schema_matches_literal, observe
from substrate_tools.calculator import CALCULATOR
from substrate_tools.web_tools import WEB_FETCH_MAX_BYTES
from tests.support.tool_argument_suite import TABLE_FOLDER, file_and_shell_tools
from tests.support.tool_schemas import GOLDEN_SCHEMAS


def _page(url: str, body: bytes, length: str | None) -> addinfourl:
    headers = Message()
    if length is not None:
        headers["Content-Length"] = length
    return addinfourl(io.BytesIO(body), headers, url)


def _urlopen(request: urllib.request.Request, timeout: float) -> addinfourl:
    url = request.full_url
    if "boom" in url:
        raise OSError("stubbed: connection refused")
    if "big" in url:
        length = WEB_FETCH_MAX_BYTES + 100
        return _page(url, b"x" * length, str(length))
    if "badlen" in url:
        return _page(url, b"body", "not-a-number")
    if "nolen" in url:
        return _page(url, b"\xff\xfeno length", None)
    return _page(url, b"hello " + url.encode(), str(6 + len(url)))


_WEB_FETCH_CASES = table_rows(TABLE_FOLDER, "rest_of_suite", "web_fetch_cases", result=pair)


@pytest.mark.parametrize(
    ("label", "named", "args", "result"),
    _WEB_FETCH_CASES,
    ids=[case[0] for case in _WEB_FETCH_CASES],
)
def test_a_fetch_gives_the_recorded_text_or_refusal(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    label: str,
    named: dict[str, Any],
    args: list[Any],
    result: object,
) -> None:
    monkeypatch.setattr(urllib.request, "urlopen", _urlopen)

    assert observe(file_and_shell_tools(tmp_path), "web_fetch", named) == (args, result)


_SUMS = [
    pytest.param(name, named, args, result, id=f"{name} {label}")
    for name in CALCULATOR
    for label, named, args, result in table_rows(
        TABLE_FOLDER, "rest_of_suite", f"{name}_cases", result=pair
    )
]


@pytest.mark.parametrize(("name", "named", "args", "result"), _SUMS)
def test_a_sum_is_the_recorded_one(
    name: str, named: dict[str, Any], args: list[Any], result: object
) -> None:
    assert observe(CALCULATOR, name, named) == (args, result)


@pytest.mark.parametrize("name", CALCULATOR)
def test_the_calculators_schema_is_the_recorded_one(name: str) -> None:
    assert_schema_matches_literal(GOLDEN_SCHEMAS, CALCULATOR, name)
