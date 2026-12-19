# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Defines the tools that read, list, search, edit and write files."""

from __future__ import annotations

import fnmatch
import os
import re
import threading
from pathlib import Path
from typing import Annotated, Any

from msgspec import Meta, Struct

from substrate.tools.exceptions import ToolCancelledError
from substrate.tools.tool import ToolContext
from substrate.tools.utils import as_boolean, positive_integer, resolve_path

MAX_READ_LINES = 2000
_MAX_LINE_CHARS = 2000
MAX_GREP_HITS = 100
MAX_GLOB_HITS = 200


class ReadFile(Struct, frozen=True):
    path: str
    offset: Annotated[int, Meta(ge=1)] = 1
    limit: Annotated[int, Meta(ge=1)] = MAX_READ_LINES


class ListDir(Struct, frozen=True):
    path: str


class Glob(Struct, frozen=True):
    pattern: str
    root: str = "."


class Grep(Struct, frozen=True):
    regex: str
    path: str = "."


class EditFile(Struct, frozen=True):
    path: str
    search: str
    replace: str
    replace_all: bool = False


class WriteFile(Struct, frozen=True):
    path: str
    text: str


def read_file(root: Path, args: ReadFile, ctx: ToolContext | None = None) -> str:
    path = resolve_path(root, args.path)
    offset = positive_integer(args.offset, "offset", 1)
    limit = positive_integer(args.limit, "limit", MAX_READ_LINES)
    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines:
        return "(file is empty)"
    start = max(offset, 1)
    window = lines[start - 1 : start - 1 + max(limit, 0)]
    if not window:
        return f"(no lines at offset {start}; the file has {len(lines)} line(s))"

    def _render(i: int, line: str) -> str:
        if len(line) <= _MAX_LINE_CHARS:
            return f"{start + i}\t{line}"
        cut = line[:_MAX_LINE_CHARS]
        return f"{start + i}\t{cut}… [line {len(line)} chars; first {_MAX_LINE_CHARS} shown]"

    out = [_render(i, line) for i, line in enumerate(window)]
    shown_end = start - 1 + len(window)
    if shown_end < len(lines):
        out.append(
            f"… {len(lines) - shown_end} more line(s); read_file(path, {shown_end + 1}) for the rest"
        )
    return "\n".join(out)


def list_dir(root: Path, args: ListDir, ctx: ToolContext | None = None) -> list[str]:
    p = resolve_path(root, args.path)
    return sorted(e.name + ("/" if e.is_dir() else "") for e in p.iterdir())


def walk_files(where: Path, ctx: ToolContext | None = None) -> Any:
    stop = threading.Event()
    if ctx is not None:
        ctx.on_cancel(stop.set)
    if where.is_file():
        yield where
        return
    for dirpath, dirnames, filenames in os.walk(where, followlinks=False):
        if stop.is_set():
            raise ToolCancelledError("cancelled")
        dirnames.sort()
        for name in sorted(filenames):
            yield Path(dirpath) / name


def _glob_parts_match(pat: list[str], parts: tuple[str, ...]) -> bool:
    if not pat:
        return not parts
    if pat[0] == "**":
        return any(_glob_parts_match(pat[1:], parts[i:]) for i in range(len(parts) + 1))
    return (
        bool(parts)
        and fnmatch.fnmatchcase(parts[0], pat[0])
        and _glob_parts_match(pat[1:], parts[1:])
    )


def glob(root: Path, args: Glob, ctx: ToolContext | None = None) -> list[str]:
    pattern, where = str(args.pattern), resolve_path(root, args.root)
    pat = [seg for seg in pattern.split("/") if seg not in ("", ".")]
    hits: list[str] = []
    for f in walk_files(where, ctx):
        if _glob_parts_match(pat, f.relative_to(where).parts):
            if len(hits) == MAX_GLOB_HITS:
                return [*hits, f"… (more than {MAX_GLOB_HITS} files; narrow the pattern or root)"]
            hits.append(str(f))
    return hits


def grep(root: Path, args: Grep, ctx: ToolContext | None = None) -> list[str]:
    pat_s, where = str(args.regex), resolve_path(root, args.path)
    try:
        pat = re.compile(pat_s)
    except re.error as e:
        raise ValueError(f"grep: invalid regex {pat_s!r}: {e}") from e
    hits: list[str] = []
    for f in walk_files(where, ctx):
        try:
            for n, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
                if pat.search(line):
                    hits.append(f"{f}:{n}: {line.strip()[:120]}")
                    if len(hits) >= MAX_GREP_HITS:
                        hits.append(
                            f"… (capped at {MAX_GREP_HITS} matches; narrow the pattern or path)"
                        )
                        return hits
        except (UnicodeDecodeError, OSError):
            continue
    return hits


def edit_file(root: Path, args: EditFile, ctx: ToolContext | None = None) -> str:
    path, search, replace = resolve_path(root, args.path), str(args.search), str(args.replace)
    replace_all = as_boolean(args.replace_all)
    text = path.read_text(encoding="utf-8")
    n = text.count(search)
    if n == 0:
        raise ValueError(f"edit_file: search text not found in {path}")
    if n > 1 and not replace_all:
        raise ValueError(
            f"edit_file: search text is not unique in {path} ({n} occurrences) — add surrounding "
            "context to match one place, or pass replace_all=true to change every occurrence"
        )
    path.write_text(text.replace(search, replace), encoding="utf-8")
    return f"edited {path} ({n} replacement{'s' if n != 1 else ''})"


def write_file(root: Path, args: WriteFile, ctx: ToolContext | None = None) -> str:
    path = resolve_path(root, args.path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(str(args.text), encoding="utf-8")
    return f"wrote {len(str(args.text))} bytes to {path}"
