---
id: 079
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 079 — the recorded calls of four tools are compared as they are

## scope

`tests/substrate_tools/test_edit_and_write_arguments.py` and `tests/substrate_tools/test_fetch_and_calculator_arguments.py` name their tests for what they check, take the folder of the tables from the shared module, and hold no `Any` by itself.

## prerequisites

- 067, 069, 071 (the modules under test)
- 076 (`TABLE_FOLDER`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/substrate_tools/test_edit_and_write_arguments.py`
- `tests/substrate_tools/test_fetch_and_calculator_arguments.py`
- `tests/support/tool_argument_suite.py`, as card 076 leaves it
- `src/substrate/testing_support/tool_argument_tables.py`

## signal contract

### Emits

- none; tests only

### Consumes

- the files under `context_files`

### Invariants

- Every recorded case is still run, and every assertion stays.

## artifact contract

### Files created

- none

### Files modified

- `tests/substrate_tools/test_edit_and_write_arguments.py`
- `tests/substrate_tools/test_fetch_and_calculator_arguments.py`

### Edits

**`test_edit_and_write_arguments.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the recorded arguments, results and file trees of edit_file and write_file."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest

from substrate.testing_support.tool_argument_tables import pair, table_rows
from substrate.testing_support.tool_arguments import at_root, mask_root, observe
from tests.support.tool_argument_suite import TABLE_FOLDER, file_and_shell_tools


@pytest.fixture
def workspace(tmp_path: Path) -> Path:
    workspace = tmp_path / "ws"
    (workspace / "dir").mkdir(parents=True)
    (workspace / "code.py").write_text("old = 1\nold = old + old\n", encoding="utf-8")
    (workspace / "uniq.py").write_text("alpha\nbeta\n", encoding="utf-8")
    return workspace


def _files_of(folder: Path) -> dict[str, str]:
    return {
        str(path.relative_to(folder)): path.read_text(encoding="utf-8")
        for path in sorted(folder.rglob("*"))
        if path.is_file()
    }


def _with_the_files_after_it(
    workspace: Path, run: Callable[..., object]
) -> Callable[[object], list[object]]:
    return lambda args: [run(args, None), _files_of(workspace)]


def _observed(workspace: Path, name: str, named: dict[str, Any]) -> object:
    run = file_and_shell_tools(workspace)[name].run
    suite = file_and_shell_tools(workspace, wrap={name: _with_the_files_after_it(workspace, run)})
    return mask_root(observe(suite, name, at_root(named, workspace)), workspace)


_EDIT_FILE_CASES = table_rows(TABLE_FOLDER, "rest_of_suite", "edit_file_cases", result=pair)


@pytest.mark.parametrize(
    ("label", "named", "args", "result"),
    _EDIT_FILE_CASES,
    ids=[case[0] for case in _EDIT_FILE_CASES],
)
def test_an_edit_leaves_the_recorded_files(
    workspace: Path, label: str, named: dict[str, Any], args: list[Any], result: object
) -> None:
    assert _observed(workspace, "edit_file", named) == (args, result)


_WRITE_FILE_CASES = table_rows(TABLE_FOLDER, "rest_of_suite", "write_file_cases", result=pair)


@pytest.mark.parametrize(
    ("label", "named", "args", "result"),
    _WRITE_FILE_CASES,
    ids=[case[0] for case in _WRITE_FILE_CASES],
)
def test_a_write_leaves_the_recorded_files(
    workspace: Path, label: str, named: dict[str, Any], args: list[Any], result: object
) -> None:
    assert _observed(workspace, "write_file", named) == (args, result)
```

**`test_fetch_and_calculator_arguments.py`**, the whole file. New:

```python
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
```

### Content assertions

- `sh -c '! grep -nE "class _Page|parents\[1\]" tests/substrate_tools/test_fetch_and_calculator_arguments.py tests/substrate_tools/test_edit_and_write_arguments.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/substrate_tools/test_edit_and_write_arguments.py tests/substrate_tools/test_fetch_and_calculator_arguments.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,E722,BLE001,S110,B904,PT011 tests/substrate_tools/test_edit_and_write_arguments.py tests/substrate_tools/test_fetch_and_calculator_arguments.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/substrate_tools/test_edit_and_write_arguments.py tests/substrate_tools/test_fetch_and_calculator_arguments.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/substrate_tools/test_edit_and_write_arguments.py tests/substrate_tools/test_fetch_and_calculator_arguments.py` returns 0

## observation contract

None; the tests are the check.

## rules

- 12: `file_and_shell_tools` wraps a tool already. `urllib.response.addinfourl` is the answer `urlopen` gives for a page that is not from HTTP, so the stand-in class goes. The two tests of the calculator are one with the cases of both.
- 18: the files are made by a fixture before the call, where the wrapped tool made them while it ran.
- 21: only the network is replaced.

## done criteria

Every case of the six tables runs, and no class stands in for a page.

## notes

`observe` calls a tool without a context, so the wrapper passes `None`, which each tool takes as no context.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
