# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Sprint 432: read_image, fetch_url_image, list_dir, glob and grep read typed args Structs decoded
from the UNCHANGED recorded positional list. For each, a verbatim copy of the pre-seam list body is
the byte reference: the recorded ToolCall.args, the ToolResult payload bytes, the error type and text
are identical, and args_schema(Struct) equals the tool's pre-437 schema literal entry."""

from __future__ import annotations

import os
import re
import struct
import subprocess
import zlib
from pathlib import Path
from typing import Any

import msgspec
import pytest
from tests.support.tool_bytes import (
    Case,
    assert_schema_matches_literal,
    assert_tool_bytes_identical,
    cancel_ctx,
    golden_tool_schema,
)

from substrate.topologies.tool_loop import tools as T
from substrate.topologies.tool_loop.tools import (
    _MAX_GLOB_HITS,
    _MAX_GREP_HITS,
    FetchUrlImage,
    Glob,
    Grep,
    ListDir,
    ReadImage,
    Tool,
    _as_bool,
    _glob_parts_match,
    _resolve,
    _walk_files,
    args_schema,
    decode_args,
    full_suite,
)

# ── verbatim copies of the pre-seam list bodies (the byte reference) ──────────────────────────────


def _old_read_image(root: Path, a: list[Any]) -> dict[str, Any]:
    from substrate.kernel.runtime import current_record_root
    from substrate.kernel.record.blobstore import BlobStore

    import tempfile

    path = _resolve(root, a[0])
    probe = subprocess.run(
        ["sips", "-g", "pixelWidth", "-g", "pixelHeight", str(path)],
        capture_output=True,
        text=True,
        check=False,
    )
    width: int | None = None
    height: int | None = None
    for line in probe.stdout.splitlines():
        key, _, value = line.partition(":")
        if key.strip() == "pixelWidth":
            width = int(value.strip())
        elif key.strip() == "pixelHeight":
            height = int(value.strip())
    if probe.returncode != 0 or width is None or height is None:
        raise ValueError(f"read_image: {path} is not an image (sips could not read it)")

    tmp: str | None = None
    try:
        if width > 1568 or height > 1568:
            fd, tmp = tempfile.mkstemp(suffix=".png")
            os.close(fd)
            subprocess.run(
                ["sips", "-Z", "1568", str(path), "--out", tmp],
                check=True,
                capture_output=True,
            )
            data = Path(tmp).read_bytes()
            reprobe = subprocess.run(
                ["sips", "-g", "pixelWidth", "-g", "pixelHeight", tmp],
                capture_output=True,
                text=True,
                check=False,
            )
            width = height = None
            for line in reprobe.stdout.splitlines():
                key, _, value = line.partition(":")
                if key.strip() == "pixelWidth":
                    width = int(value.strip())
                elif key.strip() == "pixelHeight":
                    height = int(value.strip())
            if width is None or height is None:
                raise ValueError(f"read_image: {path} is not an image (sips could not read it)")
        else:
            data = path.read_bytes()

        rec_root = current_record_root()
        if rec_root is None:
            raise RuntimeError("read_image: no active run record (the tool runs outside a run)")
        ref = BlobStore(rec_root).put(data)
        return {"$blob": ref.sha256, "bytes": ref.bytes, "width": width, "height": height}
    finally:
        if tmp is not None:
            os.unlink(tmp)


def _old_fetch_url_image(root: Path, a: list[Any]) -> dict[str, Any]:
    import tempfile

    url = str(a[0])
    if not (url.startswith("http://") or url.startswith("https://")):
        raise ValueError(f"fetch_url_image takes an http(s) URL, not {url!r}")

    chrome = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
    if not Path(chrome).exists():
        raise RuntimeError(
            "fetch_url_image: Google Chrome not found at /Applications/Google Chrome.app"
        )

    fd, tmp = tempfile.mkstemp(suffix=".png")
    os.close(fd)
    try:
        cmd = [
            chrome,
            "--headless",
            "--disable-gpu",
            f"--screenshot={tmp}",
            "--window-size=1440,900",
            url,
        ]
        r = subprocess.run(cmd, check=False, capture_output=True, timeout=60)
        if r.returncode != 0:
            cmd2 = [
                chrome,
                "--headless=new",
                "--disable-gpu",
                f"--screenshot={tmp}",
                "--window-size=1440,900",
                url,
            ]
            subprocess.run(cmd2, check=True, capture_output=True, timeout=60)
        return _old_read_image(root, [tmp])
    finally:
        if os.path.exists(tmp):
            os.unlink(tmp)


def _old_list_dir(root: Path, a: list[Any]) -> list[str]:
    p = _resolve(root, a[0]) if a else root
    return sorted(e.name + ("/" if e.is_dir() else "") for e in p.iterdir())


def _old_glob(root: Path, a: list[Any]) -> list[str]:
    pattern, where = str(a[0]), (_resolve(root, a[1]) if len(a) > 1 and a[1] is not None else root)
    pat = [seg for seg in pattern.split("/") if seg not in ("", ".")]
    hits: list[str] = []
    for f in _walk_files(where):
        if _glob_parts_match(pat, f.relative_to(where).parts):
            if len(hits) == _MAX_GLOB_HITS:
                return [*hits, f"… (more than {_MAX_GLOB_HITS} files; narrow the pattern or root)"]
            hits.append(str(f))
    return hits


def _old_grep(root: Path, a: list[Any]) -> list[str]:
    pat_s, where = str(a[0]), (_resolve(root, a[1]) if len(a) > 1 and a[1] is not None else root)
    try:
        pat = re.compile(pat_s)
    except re.error as e:
        raise ValueError(f"grep: invalid regex {pat_s!r}: {e}") from e
    hits: list[str] = []
    for f in _walk_files(where):
        try:
            for n, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
                if pat.search(line):
                    hits.append(f"{f}:{n}: {line.strip()[:120]}")
                    if len(hits) >= _MAX_GREP_HITS:
                        hits.append(
                            f"… (capped at {_MAX_GREP_HITS} matches; narrow the pattern or path)"
                        )
                        return hits
        except (UnicodeDecodeError, OSError):
            continue
    return hits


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


def test_read_image_bytes_identical(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    _png(tmp_path / "small.png", 8, 6)
    _png(tmp_path / "big.png", 1700, 40)
    (tmp_path / "not_image.txt").write_text("hello", encoding="utf-8")
    blobs = tmp_path / "rec"
    blobs.mkdir()
    cases: list[Case] = [
        ("png", {"path": "small.png"}, ["small.png"]),
        ("downscaled png", {"path": "big.png"}, ["big.png"]),
        ("absolute", {"path": str(tmp_path / "small.png")}, [str(tmp_path / "small.png")]),
        ("not an image", {"path": "not_image.txt"}, ["not_image.txt"]),
        ("missing file", {"path": "nope.png"}, ["nope.png"]),
        ("path null", {"path": None}, [None]),
        ("unknown key", {"path": "small.png", "bogus": 1}, None),
    ]
    suite = _suite(tmp_path)
    # outside a run: the body raises "no active run record"; inside one it blob-stores
    assert_tool_bytes_identical(suite, "read_image", lambda a: _old_read_image(tmp_path, a), cases)
    monkeypatch.setattr(
        "substrate.kernel.runtime.current_record_root", lambda: blobs
    )  # the old body
    ctx = msgspec.structs.replace(
        cancel_ctx([]), record_root=str(blobs)
    )  # the new body reads it from ctx
    assert_tool_bytes_identical(
        suite, "read_image", lambda a: _old_read_image(tmp_path, a), cases, ctx
    )
    assert_schema_matches_literal(suite, "read_image")


def test_fetch_url_image_bytes_identical(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    def no_browser(*_a: Any, **_k: Any) -> Any:
        raise OSError("stubbed: no browser launched")

    monkeypatch.setattr(subprocess, "run", no_browser)
    cases: list[Case] = [
        ("file scheme", {"url": "file:///etc/passwd"}, ["file:///etc/passwd"]),
        ("ftp scheme", {"url": "ftp://x/y"}, ["ftp://x/y"]),
        ("bare word", {"url": "example"}, ["example"]),
        ("url not str", {"url": 5}, [5]),
        ("url null", {"url": None}, [None]),
        ("http", {"url": "http://example.invalid/"}, ["http://example.invalid/"]),
        ("https", {"url": "https://example.invalid/"}, ["https://example.invalid/"]),
        ("unknown key", {"url": "http://x", "bogus": 1}, None),
    ]
    suite = _suite(tmp_path)
    assert_tool_bytes_identical(
        suite, "fetch_url_image", lambda a: _old_fetch_url_image(tmp_path, a), cases
    )
    assert_schema_matches_literal(suite, "fetch_url_image")


def test_list_dir_bytes_identical(tmp_path: Path) -> None:
    _tree(tmp_path)
    cases: list[Case] = [
        ("relative dir", {"path": "src"}, ["src"]),
        ("dot", {"path": "."}, ["."]),
        ("absolute", {"path": str(tmp_path / "src" / "pkg")}, [str(tmp_path / "src" / "pkg")]),
        ("file not dir", {"path": "notes.txt"}, ["notes.txt"]),
        ("missing", {"path": "nope"}, ["nope"]),
        ("path null", {"path": None}, [None]),
        ("unknown key", {"path": "src", "bogus": 1}, None),
    ]
    suite = _suite(tmp_path)
    assert_tool_bytes_identical(suite, "list_dir", lambda a: _old_list_dir(tmp_path, a), cases)
    assert_schema_matches_literal(suite, "list_dir")


def test_glob_bytes_identical(tmp_path: Path) -> None:
    _tree(tmp_path)
    for i in range(_MAX_GLOB_HITS + 5):
        (tmp_path / "many").mkdir(exist_ok=True)
        (tmp_path / "many" / f"f{i:04d}.m").write_text("x", encoding="utf-8")
    cases: list[Case] = [
        ("pattern only", {"pattern": "**/*.py"}, ["**/*.py"]),
        ("pattern + root", {"pattern": "*.py", "root": "src"}, ["*.py", "src"]),
        ("root dot", {"pattern": "*.txt", "root": "."}, ["*.txt", "."]),
        ("root null via gap", {"pattern": "*.txt", "root": None}, ["*.txt", None]),
        ("absolute root", {"pattern": "*.py", "root": str(tmp_path / "src")}, None),
        ("root is a file", {"pattern": "*", "root": "notes.txt"}, ["*", "notes.txt"]),
        ("dotfile", {"pattern": ".*"}, [".*"]),
        ("no match", {"pattern": "**/*.zzz"}, ["**/*.zzz"]),
        ("capped", {"pattern": "many/*.m"}, ["many/*.m"]),
        ("pattern not str", {"pattern": 7}, [7]),
        ("pattern null", {"pattern": None}, [None]),
        ("unknown key", {"pattern": "*", "path": "."}, None),
    ]
    suite = _suite(tmp_path)
    assert_tool_bytes_identical(suite, "glob", lambda a: _old_glob(tmp_path, a), cases)
    assert_schema_matches_literal(suite, "glob")


def test_grep_bytes_identical(tmp_path: Path) -> None:
    _tree(tmp_path)
    (tmp_path / "big.txt").write_text("hit\n" * (_MAX_GREP_HITS + 20), encoding="utf-8")
    cases: list[Case] = [
        ("regex only", {"regex": "beta"}, ["beta"]),
        ("regex + path", {"regex": "beta", "path": "src"}, ["beta", "src"]),
        ("path dot", {"regex": "gamma", "path": "."}, ["gamma", "."]),
        ("path null via gap", {"regex": "beta", "path": None}, ["beta", None]),
        ("path is a file", {"regex": "beta", "path": "notes.txt"}, ["beta", "notes.txt"]),
        ("absolute path", {"regex": "alpha", "path": str(tmp_path / "src")}, None),
        ("real regex", {"regex": r"^\s+gamma\s*="}, [r"^\s+gamma\s*="]),
        ("invalid regex", {"regex": "("}, ["("]),
        ("no match", {"regex": "zzzz"}, ["zzzz"]),
        ("capped", {"regex": "hit"}, ["hit"]),
        ("regex not str", {"regex": 7}, [7]),
        ("regex null", {"regex": None}, [None]),
        ("unknown key", {"regex": "beta", "pattern": "x"}, None),
    ]
    suite = _suite(tmp_path)
    assert_tool_bytes_identical(suite, "grep", lambda a: _old_grep(tmp_path, a), cases)
    assert_schema_matches_literal(suite, "grep")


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
