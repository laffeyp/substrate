# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Sprint 432: read_image, fetch_url_image, list_dir, glob and grep read typed args Structs decoded
from the UNCHANGED recorded positional list. For each, the tables pin what the pre-seam list body
produced: the recorded ToolCall.args, the ToolResult payload, the error type and text; and
args_schema(Struct) equals the tool's pre-437 schema literal entry."""

from __future__ import annotations

import struct
import subprocess
import zlib
from pathlib import Path
from typing import Any

import msgspec
import pytest
from tests.support.tool_bytes import (
    assert_schema_matches_literal,
    at_root,
    cancel_ctx,
    golden_tool_schema,
    mask_root,
    observe,
)

from substrate.tools import tools as T
from substrate.tools.tools import (
    _MAX_GLOB_HITS,
    _MAX_GREP_HITS,
    FetchUrlImage,
    Glob,
    Grep,
    ListDir,
    ReadImage,
    Tool,
    _as_bool,
    args_schema,
    decode_args,
    full_suite,
)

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
    return full_suite(root)


# ── the five tools, old vs new ────────────────────────────────────────────────────────────────────


def test_read_family_tools_carry_their_structs() -> None:
    suite = full_suite(".")
    expected = {
        "read_file": T.ReadFile,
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


_READ_IMAGE_CASES = [
    (
        "png",
        {"path": "small.png"},
        ["small.png"],
        ("RuntimeError", "read_image: no active run record (the tool runs outside a run)"),
        ("ok", {"width": 8, "height": 6}),
    ),
    (
        "downscaled png",
        {"path": "big.png"},
        ["big.png"],
        ("RuntimeError", "read_image: no active run record (the tool runs outside a run)"),
        ("ok", {"width": 1568, "height": 37}),
    ),
    (
        "absolute",
        {"path": "<root>/small.png"},
        ["<root>/small.png"],
        ("RuntimeError", "read_image: no active run record (the tool runs outside a run)"),
        ("ok", {"width": 8, "height": 6}),
    ),
    (
        "not an image",
        {"path": "not_image.txt"},
        ["not_image.txt"],
        ("ValueError", "invalid literal for int() with base 10: '<nil>'"),
        ("ValueError", "invalid literal for int() with base 10: '<nil>'"),
    ),
    (
        "missing file",
        {"path": "nope.png"},
        ["nope.png"],
        ("ValueError", "read_image: <root>/nope.png is not an image (sips could not read it)"),
        ("ValueError", "read_image: <root>/nope.png is not an image (sips could not read it)"),
    ),
    (
        "path null",
        {"path": None},
        [None],
        ("ValueError", "read_image: <root>/None is not an image (sips could not read it)"),
        ("ValueError", "read_image: <root>/None is not an image (sips could not read it)"),
    ),
    (
        "unknown key",
        {"path": "small.png", "bogus": 1},
        [{"__arg_error__": "read_image: unknown argument(s) ['bogus']; it takes path"}],
        None,
        None,
    ),
]


@pytest.mark.parametrize(
    ("label", "named", "args", "outside_run", "in_run"),
    _READ_IMAGE_CASES,
    ids=[c[0] for c in _READ_IMAGE_CASES],
)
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


@pytest.mark.parametrize(
    ("label", "named", "args", "outside_run", "in_run"),
    _READ_IMAGE_CASES,
    ids=[c[0] for c in _READ_IMAGE_CASES],
)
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


_FETCH_URL_IMAGE_CASES = [
    (
        "file scheme",
        {"url": "file:///etc/passwd"},
        ["file:///etc/passwd"],
        ("ValueError", "fetch_url_image takes an http(s) URL, not 'file:///etc/passwd'"),
    ),
    (
        "ftp scheme",
        {"url": "ftp://x/y"},
        ["ftp://x/y"],
        ("ValueError", "fetch_url_image takes an http(s) URL, not 'ftp://x/y'"),
    ),
    (
        "bare word",
        {"url": "example"},
        ["example"],
        ("ValueError", "fetch_url_image takes an http(s) URL, not 'example'"),
    ),
    (
        "url not str",
        {"url": 5},
        [5],
        ("ValueError", "fetch_url_image takes an http(s) URL, not '5'"),
    ),
    (
        "url null",
        {"url": None},
        [None],
        ("ValueError", "fetch_url_image takes an http(s) URL, not 'None'"),
    ),
    (
        "http",
        {"url": "http://example.invalid/"},
        ["http://example.invalid/"],
        ("OSError", "stubbed: no browser launched"),
    ),
    (
        "https",
        {"url": "https://example.invalid/"},
        ["https://example.invalid/"],
        ("OSError", "stubbed: no browser launched"),
    ),
    (
        "unknown key",
        {"url": "http://x", "bogus": 1},
        [{"__arg_error__": "fetch_url_image: unknown argument(s) ['bogus']; it takes url"}],
        None,
    ),
]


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


_LIST_DIR_CASES = [
    ("relative dir", {"path": "src"}, ["src"], ("ok", ["a.py", "pkg/"])),
    ("dot", {"path": "."}, ["."], ("ok", [".hidden", "bin.dat", "notes.txt", "src/"])),
    ("absolute", {"path": "<root>/src/pkg"}, ["<root>/src/pkg"], ("ok", ["b.py"])),
    (
        "file not dir",
        {"path": "notes.txt"},
        ["notes.txt"],
        ("NotADirectoryError", "[Errno 20] Not a directory: '<root>/notes.txt'"),
    ),
    (
        "missing",
        {"path": "nope"},
        ["nope"],
        ("FileNotFoundError", "[Errno 2] No such file or directory: '<root>/nope'"),
    ),
    (
        "path null",
        {"path": None},
        [None],
        ("FileNotFoundError", "[Errno 2] No such file or directory: '<root>/None'"),
    ),
    (
        "unknown key",
        {"path": "src", "bogus": 1},
        [{"__arg_error__": "list_dir: unknown argument(s) ['bogus']; it takes path"}],
        None,
    ),
]


@pytest.mark.parametrize(
    ("label", "named", "args", "result"), _LIST_DIR_CASES, ids=[c[0] for c in _LIST_DIR_CASES]
)
def test_list_dir_pinned(
    tmp_path: Path, label: str, named: dict[str, Any], args: list[Any], result: Any
) -> None:
    _tree(tmp_path)
    observed = observe(_suite(tmp_path), "list_dir", at_root(named, tmp_path))
    assert mask_root(observed, tmp_path) == (args, result)


_GLOB_CASES = [
    (
        "pattern only",
        {"pattern": "**/*.py"},
        ["**/*.py"],
        ("ok", ["<root>/src/a.py", "<root>/src/pkg/b.py"]),
    ),
    (
        "pattern + root",
        {"pattern": "*.py", "root": "src"},
        ["*.py", "src"],
        ("ok", ["<root>/src/a.py"]),
    ),
    ("root dot", {"pattern": "*.txt", "root": "."}, ["*.txt", "."], ("ok", ["<root>/notes.txt"])),
    (
        "root null via gap",
        {"pattern": "*.txt", "root": None},
        ["*.txt", None],
        ("ok", ["<root>/notes.txt"]),
    ),
    (
        "absolute root",
        {"pattern": "*.py", "root": "<root>/src"},
        ["*.py", "<root>/src"],
        ("ok", ["<root>/src/a.py"]),
    ),
    ("root is a file", {"pattern": "*", "root": "notes.txt"}, ["*", "notes.txt"], ("ok", [])),
    ("dotfile", {"pattern": ".*"}, [".*"], ("ok", ["<root>/.hidden"])),
    ("no match", {"pattern": "**/*.zzz"}, ["**/*.zzz"], ("ok", [])),
    (
        "capped",
        {"pattern": "many/*.m"},
        ["many/*.m"],
        (
            "ok",
            [
                *(f"<root>/many/f{i:04d}.m" for i in range(200)),
                "… (more than 200 files; narrow the pattern or root)",
            ],
        ),
    ),
    ("pattern not str", {"pattern": 7}, [7], ("ok", [])),
    ("pattern null", {"pattern": None}, [None], ("ok", [])),
    (
        "unknown key",
        {"pattern": "*", "path": "."},
        [{"__arg_error__": "glob: unknown argument(s) ['path']; it takes pattern, root"}],
        None,
    ),
]


@pytest.mark.parametrize(
    ("label", "named", "args", "result"), _GLOB_CASES, ids=[c[0] for c in _GLOB_CASES]
)
def test_glob_pinned(
    tmp_path: Path, label: str, named: dict[str, Any], args: list[Any], result: Any
) -> None:
    _tree(tmp_path)
    (tmp_path / "many").mkdir()
    for i in range(_MAX_GLOB_HITS + 5):
        (tmp_path / "many" / f"f{i:04d}.m").write_text("x", encoding="utf-8")
    observed = observe(_suite(tmp_path), "glob", at_root(named, tmp_path))
    assert mask_root(observed, tmp_path) == (args, result)


_GREP_CASES = [
    (
        "regex only",
        {"regex": "beta"},
        ["beta"],
        (
            "ok",
            [
                "<root>/.hidden:1: beta hidden",
                "<root>/notes.txt:1: beta line",
                "<root>/src/a.py:2: beta = 2",
                "<root>/src/pkg/b.py:1: beta = 3",
            ],
        ),
    ),
    (
        "regex + path",
        {"regex": "beta", "path": "src"},
        ["beta", "src"],
        ("ok", ["<root>/src/a.py:2: beta = 2", "<root>/src/pkg/b.py:1: beta = 3"]),
    ),
    (
        "path dot",
        {"regex": "gamma", "path": "."},
        ["gamma", "."],
        ("ok", ["<root>/src/pkg/b.py:2: gamma = 4"]),
    ),
    (
        "path null via gap",
        {"regex": "beta", "path": None},
        ["beta", None],
        (
            "ok",
            [
                "<root>/.hidden:1: beta hidden",
                "<root>/notes.txt:1: beta line",
                "<root>/src/a.py:2: beta = 2",
                "<root>/src/pkg/b.py:1: beta = 3",
            ],
        ),
    ),
    (
        "path is a file",
        {"regex": "beta", "path": "notes.txt"},
        ["beta", "notes.txt"],
        ("ok", ["<root>/notes.txt:1: beta line"]),
    ),
    (
        "absolute path",
        {"regex": "alpha", "path": "<root>/src"},
        ["alpha", "<root>/src"],
        ("ok", ["<root>/src/a.py:1: alpha = 1"]),
    ),
    (
        "real regex",
        {"regex": "^\\s+gamma\\s*="},
        ["^\\s+gamma\\s*="],
        ("ok", ["<root>/src/pkg/b.py:2: gamma = 4"]),
    ),
    (
        "invalid regex",
        {"regex": "("},
        ["("],
        ("ValueError", "grep: invalid regex '(': missing ), unterminated subpattern at position 0"),
    ),
    ("no match", {"regex": "zzzz"}, ["zzzz"], ("ok", [])),
    (
        "capped",
        {"regex": "hit"},
        ["hit"],
        (
            "ok",
            [
                *(f"<root>/big.txt:{n}: hit" for n in range(1, 101)),
                "… (capped at 100 matches; narrow the pattern or path)",
            ],
        ),
    ),
    ("regex not str", {"regex": 7}, [7], ("ok", [])),
    ("regex null", {"regex": None}, [None], ("ok", [])),
    (
        "unknown key",
        {"regex": "beta", "pattern": "x"},
        [{"__arg_error__": "grep: unknown argument(s) ['pattern']; it takes regex, path"}],
        None,
    ),
]


@pytest.mark.parametrize(
    ("label", "named", "args", "result"), _GREP_CASES, ids=[c[0] for c in _GREP_CASES]
)
def test_grep_pinned(
    tmp_path: Path, label: str, named: dict[str, Any], args: list[Any], result: Any
) -> None:
    _tree(tmp_path)
    (tmp_path / "big.txt").write_text("hit\n" * (_MAX_GREP_HITS + 20), encoding="utf-8")
    observed = observe(_suite(tmp_path), "grep", at_root(named, tmp_path))
    assert mask_root(observed, tmp_path) == (args, result)


@pytest.mark.parametrize("name", ["read_image", "fetch_url_image", "list_dir", "glob", "grep"])
def test_schema_matches_the_literal(tmp_path: Path, name: str) -> None:
    assert_schema_matches_literal(_suite(tmp_path), name)


# ── the Structs themselves ────────────────────────────────────────────────────────────────────────


def test_decode_builds_each_struct_by_field_order() -> None:
    suite = full_suite(".")
    assert decode_args(suite["read_image"], ["p"]) == ReadImage("p")
    assert decode_args(suite["fetch_url_image"], ["http://x"]) == FetchUrlImage("http://x")
    assert decode_args(suite["list_dir"], ["d"]) == ListDir("d")
    assert decode_args(suite["glob"], ["*.py"]) == Glob("*.py")
    assert decode_args(suite["glob"], ["*.py", None]) == Glob("*.py")
    assert decode_args(suite["glob"], ["*.py", "src"]) == Glob("*.py", "src")
    assert decode_args(suite["grep"], ["x"]) == Grep("x")
    assert decode_args(suite["grep"], ["x", "src"]) == Grep("x", "src")
    # an unvalidated element is carried as given; the body's str()/_resolve own the coercion
    assert decode_args(suite["grep"], [7, 8]) == Grep(7, 8)  # type: ignore[arg-type]


def test_schemas_are_the_literals_and_no_minimum_is_invented() -> None:
    for name, args_cls in (
        ("read_image", ReadImage),
        ("fetch_url_image", FetchUrlImage),
        ("list_dir", ListDir),
        ("glob", Glob),
        ("grep", Grep),
    ):
        assert args_schema(args_cls) == golden_tool_schema(name), name
        assert "minimum" not in str(args_schema(args_cls))  # no Meta(ge=) on these Structs


def test_as_bool_still_lives_in_tools() -> None:
    assert _as_bool("false") is False  # the coercion helpers stay in the bodies' module
