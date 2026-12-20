---
id: 078
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 078 — the tests of the reading tools read the shared tables

## scope

`tests/substrate_tools/test_read_tool_arguments.py` reads its recorded tables through `table_rows` and takes its suite from `tests/support/tool_argument_suite.py`, in place of its own copies of both, and holds no `Any` by itself.

## prerequisites

- 063 (changes the file)
- 067, 068 (the modules under test)
- 076 (`TABLE_FOLDER`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/substrate_tools/test_read_tool_arguments.py`, as card 063 leaves it
- `tests/support/tool_argument_suite.py`, as card 076 leaves it
- `src/substrate/testing_support/tool_argument_tables.py`
- `src/substrate/testing_support/tool_arguments.py`
- `src/substrate_tools/image_tools.py`, as card 068 leaves it

## signal contract

### Emits

- none; tests only

### Consumes

- the files under `context_files`

### Invariants

- Every recorded case is still run, and every assertion stays.
- Only `sips` and Chrome, programs outside the library, are replaced.

## artifact contract

### Files created

- none

### Files modified

- `tests/substrate_tools/test_read_tool_arguments.py`

### Edits

The whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests read_image, fetch_url_image, list_dir, glob and grep against their recorded tables."""

from __future__ import annotations

import struct
import subprocess
import zlib
from pathlib import Path
from typing import Any

import msgspec
import pytest

from substrate.testing_support.tool_argument_tables import pair, table_rows
from substrate.testing_support.tool_arguments import (
    assert_schema_matches_literal,
    at_root,
    cancel_ctx,
    golden_tool_schema,
    mask_root,
    observe,
    positional,
)
from substrate_tools.file_tools import MAX_GLOB_HITS, MAX_GREP_HITS, Glob, Grep, ListDir
from substrate_tools.image_tools import FetchUrlImage, ReadImage
from substrate_tools.tool import ToolContext
from substrate_tools.tool_arguments import arguments_schema
from tests.support.host_tools import requires_sips
from tests.support.tool_argument_suite import TABLE_FOLDER, file_and_shell_tools
from tests.support.tool_schemas import GOLDEN_SCHEMAS

_CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


def _png(path: Path, width: int, height: int) -> None:
    def chunk(tag: bytes, data: bytes) -> bytes:
        body = tag + data
        return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body))

    rows = b"".join(b"\x00" + b"\xff\x00\x00" * width for _ in range(height))
    path.write_bytes(
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(rows))
        + chunk(b"IEND", b"")
    )


def _images(root: Path) -> None:
    _png(root / "small.png", 8, 6)
    _png(root / "big.png", 1700, 40)
    (root / "not_image.txt").write_text("hello", encoding="utf-8")


def _tree(root: Path) -> None:
    (root / "src" / "pkg").mkdir(parents=True)
    (root / "src" / "a.py").write_text("alpha = 1\nbeta = 2\n", encoding="utf-8")
    (root / "src" / "pkg" / "b.py").write_text("beta = 3\n  gamma = 4  \n", encoding="utf-8")
    (root / "notes.txt").write_text("beta line\n", encoding="utf-8")
    (root / ".hidden").write_text("beta hidden\n", encoding="utf-8")
    (root / "bin.dat").write_bytes(b"\xff\xfe\x00beta")


def _in_a_run(root: Path) -> ToolContext:
    record_root = root / "rec"
    record_root.mkdir()
    return msgspec.structs.replace(cancel_ctx([]), record_root=str(record_root))


def _without_its_blob(stored: dict[str, Any]) -> dict[str, Any]:
    assert stored["$blob"].startswith("sha256:")
    assert stored["bytes"] > 0
    return {key: value for key, value in stored.items() if key not in ("$blob", "bytes")}


def _rows(key: str) -> list[tuple[Any, ...]]:
    return table_rows(TABLE_FOLDER, "read_family", key, result=pair)


_READ_IMAGE_CASES = [
    pytest.param(*row, id=row[0], marks=requires_sips if row[3] is not None else ())
    for row in table_rows(
        TABLE_FOLDER, "read_family", "read_image_cases", outside_run=pair, in_run=pair
    )
]


@pytest.mark.parametrize(("label", "named", "args", "outside_run", "in_run"), _READ_IMAGE_CASES)
def test_an_image_read_outside_a_run_is_refused(
    tmp_path: Path,
    label: str,
    named: dict[str, Any],
    args: list[Any],
    outside_run: object,
    in_run: object,
) -> None:
    _images(tmp_path)

    observed = observe(file_and_shell_tools(tmp_path), "read_image", at_root(named, tmp_path))

    assert mask_root(observed, tmp_path) == (args, outside_run)


@pytest.mark.parametrize(("label", "named", "args", "outside_run", "in_run"), _READ_IMAGE_CASES)
def test_an_image_read_in_a_run_is_stored_in_its_record(
    tmp_path: Path,
    label: str,
    named: dict[str, Any],
    args: list[Any],
    outside_run: object,
    in_run: object,
) -> None:
    _images(tmp_path)
    context = _in_a_run(tmp_path)

    recorded, result = observe(
        file_and_shell_tools(tmp_path), "read_image", at_root(named, tmp_path), context
    )

    if result is not None and result[0] == "ok":
        result = ("ok", _without_its_blob(result[1]))
    assert mask_root((recorded, result), tmp_path) == (args, in_run)


@pytest.fixture
def chrome_is_installed(monkeypatch: pytest.MonkeyPatch) -> None:
    really_exists = Path.exists
    monkeypatch.setattr(
        Path, "exists", lambda path, **kw: str(path) == _CHROME or really_exists(path, **kw)
    )


_FETCH_URL_IMAGE_CASES = _rows("fetch_url_image_cases")


@pytest.mark.parametrize(
    ("label", "named", "args", "result"),
    _FETCH_URL_IMAGE_CASES,
    ids=[case[0] for case in _FETCH_URL_IMAGE_CASES],
)
def test_a_page_is_captured_only_from_an_http_address(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    chrome_is_installed: None,
    label: str,
    named: dict[str, Any],
    args: list[Any],
    result: object,
) -> None:
    def no_browser(*args: object, **kwargs: object) -> None:
        raise OSError("stubbed: no browser launched")

    monkeypatch.setattr(subprocess, "run", no_browser)

    observed = observe(file_and_shell_tools(tmp_path), "fetch_url_image", named)

    assert observed == (args, result)


@requires_sips
def test_a_captured_page_is_stored_in_the_record(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, chrome_is_installed: None
) -> None:
    really_run = subprocess.run
    launched: list[list[str]] = []

    def chrome_writes_a_png(
        command: list[str], **kwargs: object
    ) -> subprocess.CompletedProcess[Any]:
        if command[0] != _CHROME:
            return really_run(command, **kwargs)
        launched.append(command)
        target = next(part for part in command if part.startswith("--screenshot="))
        _png(Path(target.removeprefix("--screenshot=")), 8, 6)
        return subprocess.CompletedProcess(command, 0, b"", b"")

    monkeypatch.setattr(subprocess, "run", chrome_writes_a_png)

    recorded, result = observe(
        file_and_shell_tools(tmp_path),
        "fetch_url_image",
        {"url": "https://example.test/"},
        _in_a_run(tmp_path),
    )

    assert recorded == ["https://example.test/"]
    assert result is not None and result[0] == "ok"
    assert _without_its_blob(result[1]) == {"width": 8, "height": 6}
    assert len(launched) == 1


_LIST_DIR_CASES = _rows("list_dir_cases")


@pytest.mark.parametrize(
    ("label", "named", "args", "result"), _LIST_DIR_CASES, ids=[case[0] for case in _LIST_DIR_CASES]
)
def test_a_folder_is_listed_as_recorded(
    tmp_path: Path, label: str, named: dict[str, Any], args: list[Any], result: object
) -> None:
    _tree(tmp_path)

    observed = observe(file_and_shell_tools(tmp_path), "list_dir", at_root(named, tmp_path))

    assert mask_root(observed, tmp_path) == (args, result)


_GLOB_CASES = _rows("glob_cases")


@pytest.mark.parametrize(
    ("label", "named", "args", "result"), _GLOB_CASES, ids=[case[0] for case in _GLOB_CASES]
)
def test_a_glob_finds_the_recorded_files(
    tmp_path: Path, label: str, named: dict[str, Any], args: list[Any], result: object
) -> None:
    _tree(tmp_path)
    (tmp_path / "many").mkdir()
    for i in range(MAX_GLOB_HITS + 5):
        (tmp_path / "many" / f"f{i:04d}.m").write_text("x", encoding="utf-8")

    observed = observe(file_and_shell_tools(tmp_path), "glob", at_root(named, tmp_path))

    assert mask_root(observed, tmp_path) == (args, result)


_GREP_CASES = _rows("grep_cases")


@pytest.mark.parametrize(
    ("label", "named", "args", "result"), _GREP_CASES, ids=[case[0] for case in _GREP_CASES]
)
def test_a_grep_finds_the_recorded_lines(
    tmp_path: Path, label: str, named: dict[str, Any], args: list[Any], result: object
) -> None:
    _tree(tmp_path)
    (tmp_path / "big.txt").write_text("hit\n" * (MAX_GREP_HITS + 20), encoding="utf-8")

    observed = observe(file_and_shell_tools(tmp_path), "grep", at_root(named, tmp_path))

    assert mask_root(observed, tmp_path) == (args, result)


_STRUCTS = {
    "read_image": ReadImage,
    "fetch_url_image": FetchUrlImage,
    "list_dir": ListDir,
    "glob": Glob,
    "grep": Grep,
}


@pytest.mark.parametrize("name", _STRUCTS)
def test_the_schema_a_model_is_shown_is_the_recorded_one(tmp_path: Path, name: str) -> None:
    assert_schema_matches_literal(GOLDEN_SCHEMAS, file_and_shell_tools(tmp_path), name)


@pytest.mark.parametrize(("name", "args_type"), _STRUCTS.items())
def test_a_struct_gives_its_schema_and_no_least_value(
    tmp_path: Path, name: str, args_type: type[msgspec.Struct]
) -> None:
    schema = arguments_schema(args_type)

    assert file_and_shell_tools(tmp_path)[name].args_type is args_type
    assert schema == golden_tool_schema(GOLDEN_SCHEMAS, name)
    assert "minimum" not in str(schema)


@pytest.mark.parametrize(
    ("args", "decoded"),
    [
        (["p"], ReadImage("p")),
        (["http://x"], FetchUrlImage("http://x")),
        (["d"], ListDir("d")),
        (["*.py"], Glob("*.py")),
        (["*.py", None], Glob("*.py")),
        (["*.py", "src"], Glob("*.py", "src")),
        (["x"], Grep("x")),
        (["x", "src"], Grep("x", "src")),
        ([7, 8], Grep(7, 8)),  # type: ignore[arg-type]
    ],
)
def test_each_struct_is_built_by_the_order_of_its_fields(
    args: list[Any], decoded: msgspec.Struct
) -> None:
    assert positional(type(decoded), args) == decoded
```

### Content assertions

- `sh -c '! grep -nE "json\.loads|file_and_shell_suite|TaskTable" tests/substrate_tools/test_read_tool_arguments.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/substrate_tools/test_read_tool_arguments.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,E722,BLE001,S110,B904,PT011 tests/substrate_tools/test_read_tool_arguments.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/substrate_tools/test_read_tool_arguments.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/substrate_tools/test_read_tool_arguments.py` returns 0

## observation contract

None; the tests are the check. On a Mac they run the real `sips`.

## rules

- 12: `table_rows`, `pair`, `file_and_shell_tools` and `positional` were there, and the file had a copy of three of them.
- 21: each test checks one thing. The browser and `sips` are the outside world.

## done criteria

The file reads no JSON and builds no suite.

## notes

The old `test_read_family_tools_carry_their_structs` is the first assertion of `test_a_struct_gives_its_schema_and_no_least_value`; its case of `read_file` is in `test_argument_decode.py`, which compares every tool.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
