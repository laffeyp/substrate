# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Sprint 432: read_image, fetch_url_image, list_dir, glob and grep read typed args Structs decoded
from the UNCHANGED recorded positional list. For each, the tables pin what the pre-seam list body
produced: the recorded ToolCall.args, the ToolResult payload, the error type and text; and
arguments_schema(Struct) equals the tool's pre-437 schema literal entry."""

from __future__ import annotations

import json
import struct
import subprocess
import zlib
from collections.abc import Callable
from pathlib import Path
from typing import Any

import msgspec
import pytest
from substrate.agents.testing.tool_arguments import (
    assert_schema_matches_literal,
    cancel_ctx,
    golden_tool_schema,
)
from tests.support.host_tools import requires_sips
from tests.support.tool_bytes import GOLDEN_SCHEMAS, at_root, mask_root, observe

from substrate.agents.tools.file_tools import (
    MAX_GLOB_HITS,
    MAX_GREP_HITS,
    Glob,
    Grep,
    ListDir,
    ReadFile,
)
from substrate.agents.tools.image_tools import FetchUrlImage, ReadImage
from substrate.agents.tools.tool import Tool, as_boolean
from substrate.agents.tools.tool_arguments import arguments_schema, decode_arguments
from substrate.agents.tools.background_tasks import TaskTable
from substrate.home import substrate_home
from substrate.agents.tools.suite import file_and_shell_suite
from substrate.tools import SUBSTRATE_LAUNCH_VARS

# ── fixtures ──────────────────────────────────────────────────────────────────────────────────────


def _png(path: Path, w: int, h: int) -> None:
    def chunk(tag: bytes, data: bytes) -> bytes:
        body = tag + data
        return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body))

    raw = b"".join(b"\x00" + b"\xff\x00\x00" * w for _ in range(h))
    path.write_bytes(
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(raw))
        + chunk(b"IEND", b"")
    )


def _tree(root: Path) -> None:
    (root / "src" / "pkg").mkdir(parents=True)
    (root / "src" / "a.py").write_text("alpha = 1\nbeta = 2\n", encoding="utf-8")
    (root / "src" / "pkg" / "b.py").write_text("beta = 3\n  gamma = 4  \n", encoding="utf-8")
    (root / "notes.txt").write_text("beta line\n", encoding="utf-8")
    (root / ".hidden").write_text("beta hidden\n", encoding="utf-8")
    (root / "bin.dat").write_bytes(b"\xff\xfe\x00beta")


def _suite(root: Path) -> dict[str, Tool]:
    return file_and_shell_suite(
        root,
        owner="test",
        tasks=TaskTable(substrate_home() / "bash"),
        environment_exclusions=SUBSTRATE_LAUNCH_VARS,
    )


# ── the five tools, old vs new ────────────────────────────────────────────────────────────────────


def test_read_family_tools_carry_their_structs() -> None:
    suite = file_and_shell_suite(
        Path("."),
        owner="test",
        tasks=TaskTable(substrate_home() / "bash"),
        environment_exclusions=SUBSTRATE_LAUNCH_VARS,
    )
    expected = {
        "read_file": ReadFile,
        "read_image": ReadImage,
        "fetch_url_image": FetchUrlImage,
        "list_dir": ListDir,
        "glob": Glob,
        "grep": Grep,
    }
    # sprint 433 migrates the rest of the suite; the 432 set is a subset of the migrated tools
    migrated = {n: t.args_type for n, t in suite.items() if t.args_type is not None}
    assert {n: migrated[n] for n in expected} == expected


_CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


def _read_image_workspace(root: Path) -> Path:
    _png(root / "small.png", 8, 6)
    _png(root / "big.png", 1700, 40)
    (root / "not_image.txt").write_text("hello", encoding="utf-8")
    blobs = root / "rec"
    blobs.mkdir()
    return blobs


_TABLES = json.loads(
    (Path(__file__).resolve().parents[2] / "fixtures" / "tool_args" / "read_family.json").read_text(
        encoding="utf-8"
    )
)


def _pair(value: Any) -> tuple[Any, ...] | None:
    return None if value is None else tuple(value)


def _rows(key: str, **convert: Callable[[Any], Any]) -> list[tuple[Any, ...]]:
    return [
        tuple(convert[field](value) if field in convert else value for field, value in case.items())
        for case in _TABLES[key]
    ]


_READ_IMAGE_CASES = [
    pytest.param(*row, id=row[0], marks=requires_sips if row[3] is not None else ())
    for row in _rows("read_image_cases", outside_run=_pair, in_run=_pair)
]


@pytest.mark.parametrize(("label", "named", "args", "outside_run", "in_run"), _READ_IMAGE_CASES)
def test_read_image_outside_a_run(
    tmp_path: Path,
    label: str,
    named: dict[str, Any],
    args: list[Any],
    outside_run: Any,
    in_run: Any,
) -> None:
    _read_image_workspace(tmp_path)
    observed = observe(_suite(tmp_path), "read_image", at_root(named, tmp_path))
    assert mask_root(observed, tmp_path) == (args, outside_run)


@pytest.mark.parametrize(("label", "named", "args", "outside_run", "in_run"), _READ_IMAGE_CASES)
def test_read_image_in_a_run(
    tmp_path: Path,
    label: str,
    named: dict[str, Any],
    args: list[Any],
    outside_run: Any,
    in_run: Any,
) -> None:
    blobs = _read_image_workspace(tmp_path)
    ctx = msgspec.structs.replace(cancel_ctx([]), record_root=str(blobs))
    recorded, result = observe(_suite(tmp_path), "read_image", at_root(named, tmp_path), ctx)
    if result is not None and result[0] == "ok":
        stored = dict(result[1])
        assert stored.pop("$blob").startswith("sha256:")
        assert stored.pop("bytes") > 0
        result = ("ok", stored)
    assert mask_root((recorded, result), tmp_path) == (args, in_run)


_FETCH_URL_IMAGE_CASES = _rows("fetch_url_image_cases", result=_pair)


@pytest.mark.parametrize(
    ("label", "named", "args", "result"),
    _FETCH_URL_IMAGE_CASES,
    ids=[c[0] for c in _FETCH_URL_IMAGE_CASES],
)
def test_fetch_url_image_pinned(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    label: str,
    named: dict[str, Any],
    args: list[Any],
    result: Any,
) -> None:
    def no_browser(*_a: Any, **_k: Any) -> Any:
        raise OSError("stubbed: no browser launched")

    real_exists = Path.exists
    monkeypatch.setattr(subprocess, "run", no_browser)
    monkeypatch.setattr(
        Path, "exists", lambda self, **kw: str(self) == _CHROME or real_exists(self, **kw)
    )
    observed = observe(_suite(tmp_path), "fetch_url_image", at_root(named, tmp_path))
    assert mask_root(observed, tmp_path) == (args, result)


@requires_sips
def test_fetch_url_image_in_a_run_stores_the_capture(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    real_run = subprocess.run
    launched: list[list[str]] = []

    def chrome_writes_a_png(command: list[str], *a: Any, **k: Any) -> Any:
        if command[0] != _CHROME:
            return real_run(command, *a, **k)
        launched.append(command)
        target = next(c for c in command if c.startswith("--screenshot="))
        _png(Path(target.removeprefix("--screenshot=")), 8, 6)
        return subprocess.CompletedProcess(command, 0, b"", b"")

    real_exists = Path.exists
    monkeypatch.setattr(subprocess, "run", chrome_writes_a_png)
    monkeypatch.setattr(
        Path, "exists", lambda self, **kw: str(self) == _CHROME or real_exists(self, **kw)
    )
    blobs = tmp_path / "rec"
    blobs.mkdir()
    context = msgspec.structs.replace(cancel_ctx([]), record_root=str(blobs))
    recorded, result = observe(
        _suite(tmp_path), "fetch_url_image", {"url": "https://example.test/"}, context
    )
    assert recorded == ["https://example.test/"]
    assert result is not None
    assert result[0] == "ok"
    stored = dict(result[1])
    assert stored.pop("$blob").startswith("sha256:")
    assert stored.pop("bytes") > 0
    assert stored == {"width": 8, "height": 6}
    assert len(launched) == 1


_LIST_DIR_CASES = _rows("list_dir_cases", result=_pair)


@pytest.mark.parametrize(
    ("label", "named", "args", "result"), _LIST_DIR_CASES, ids=[c[0] for c in _LIST_DIR_CASES]
)
def test_list_dir_pinned(
    tmp_path: Path, label: str, named: dict[str, Any], args: list[Any], result: Any
) -> None:
    _tree(tmp_path)
    observed = observe(_suite(tmp_path), "list_dir", at_root(named, tmp_path))
    assert mask_root(observed, tmp_path) == (args, result)


_GLOB_CASES = _rows("glob_cases", result=_pair)


@pytest.mark.parametrize(
    ("label", "named", "args", "result"), _GLOB_CASES, ids=[c[0] for c in _GLOB_CASES]
)
def test_glob_pinned(
    tmp_path: Path, label: str, named: dict[str, Any], args: list[Any], result: Any
) -> None:
    _tree(tmp_path)
    (tmp_path / "many").mkdir()
    for i in range(MAX_GLOB_HITS + 5):
        (tmp_path / "many" / f"f{i:04d}.m").write_text("x", encoding="utf-8")
    observed = observe(_suite(tmp_path), "glob", at_root(named, tmp_path))
    assert mask_root(observed, tmp_path) == (args, result)


_GREP_CASES = _rows("grep_cases", result=_pair)


@pytest.mark.parametrize(
    ("label", "named", "args", "result"), _GREP_CASES, ids=[c[0] for c in _GREP_CASES]
)
def test_grep_pinned(
    tmp_path: Path, label: str, named: dict[str, Any], args: list[Any], result: Any
) -> None:
    _tree(tmp_path)
    (tmp_path / "big.txt").write_text("hit\n" * (MAX_GREP_HITS + 20), encoding="utf-8")
    observed = observe(_suite(tmp_path), "grep", at_root(named, tmp_path))
    assert mask_root(observed, tmp_path) == (args, result)


@pytest.mark.parametrize("name", ["read_image", "fetch_url_image", "list_dir", "glob", "grep"])
def test_schema_matches_the_literal(tmp_path: Path, name: str) -> None:
    assert_schema_matches_literal(GOLDEN_SCHEMAS, _suite(tmp_path), name)


# ── the Structs themselves ────────────────────────────────────────────────────────────────────────


def test_decode_builds_each_struct_by_field_order() -> None:
    suite = file_and_shell_suite(
        Path("."),
        owner="test",
        tasks=TaskTable(substrate_home() / "bash"),
        environment_exclusions=SUBSTRATE_LAUNCH_VARS,
    )
    assert decode_arguments(suite["read_image"], ["p"]) == ReadImage("p")
    assert decode_arguments(suite["fetch_url_image"], ["http://x"]) == FetchUrlImage("http://x")
    assert decode_arguments(suite["list_dir"], ["d"]) == ListDir("d")
    assert decode_arguments(suite["glob"], ["*.py"]) == Glob("*.py")
    assert decode_arguments(suite["glob"], ["*.py", None]) == Glob("*.py")
    assert decode_arguments(suite["glob"], ["*.py", "src"]) == Glob("*.py", "src")
    assert decode_arguments(suite["grep"], ["x"]) == Grep("x")
    assert decode_arguments(suite["grep"], ["x", "src"]) == Grep("x", "src")
    # an unvalidated element is carried as given; the body's str()/_resolve own the coercion
    assert decode_arguments(suite["grep"], [7, 8]) == Grep(7, 8)  # type: ignore[arg-type]


def test_schemas_are_the_literals_and_no_minimum_is_invented() -> None:
    for name, args_cls in (
        ("read_image", ReadImage),
        ("fetch_url_image", FetchUrlImage),
        ("list_dir", ListDir),
        ("glob", Glob),
        ("grep", Grep),
    ):
        assert arguments_schema(args_cls) == golden_tool_schema(GOLDEN_SCHEMAS, name), name
        assert "minimum" not in str(arguments_schema(args_cls))  # no Meta(ge=) on these Structs


def test_as_bool_still_lives_in_tools() -> None:
    assert as_boolean("false") is False  # the coercion helpers stay in the bodies' module
