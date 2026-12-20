# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Defines the tools that read, list, search, edit and write files."""

from __future__ import annotations

import fnmatch
import os
import re
import threading
from collections.abc import Iterator
from itertools import islice
from pathlib import Path
from typing import Annotated

from msgspec import Meta, Struct

from substrate_tools.exceptions import ToolCancelledError
from substrate_tools.tool import ToolContext
from substrate_tools.utils import as_boolean, positive_integer, resolve_path

MAX_READ_LINES = 2000
_MAX_LINE_CHARS = 2000
MAX_GREP_HITS = 100
_MAX_HIT_CHARS = 120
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
    first = positive_integer(args.offset, "offset", 1)
    limit = positive_integer(args.limit, "limit", MAX_READ_LINES)
    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines:
        return "(file is empty)"
    window = lines[first - 1 : first - 1 + limit]
    if not window:
        return f"(no lines at offset {first}; the file has {len(lines)} line(s))"
    shown = [_numbered(number, line) for number, line in enumerate(window, first)]
    following = first + len(window)
    left = len(lines) - following + 1
    if left:
        shown.append(f"… {left} more line(s); read_file(path, {following}) for the rest")
    return "\n".join(shown)


def _numbered(number: int, line: str) -> str:
    if len(line) <= _MAX_LINE_CHARS:
        return f"{number}\t{line}"
    start = line[:_MAX_LINE_CHARS]
    return f"{number}\t{start}… [line {len(line)} chars; first {_MAX_LINE_CHARS} shown]"


def list_dir(root: Path, args: ListDir, ctx: ToolContext | None = None) -> list[str]:
    folder = resolve_path(root, args.path)
    return sorted(entry.name + ("/" if entry.is_dir() else "") for entry in folder.iterdir())


def walk_files(where: Path, ctx: ToolContext | None = None) -> Iterator[Path]:
    stop = threading.Event()
    if ctx is not None:
        ctx.on_cancel(stop.set)
    if where.is_file():
        yield where
        return
    for folder, subfolders, names in os.walk(where, followlinks=False):
        if stop.is_set():
            raise ToolCancelledError("cancelled")
        subfolders.sort()
        for name in sorted(names):
            yield Path(folder) / name


def _parts_match(pattern: list[str], parts: tuple[str, ...]) -> bool:
    if not pattern:
        return not parts
    if pattern[0] == "**":
        return any(_parts_match(pattern[1:], parts[i:]) for i in range(len(parts) + 1))
    return (
        bool(parts)
        and fnmatch.fnmatchcase(parts[0], pattern[0])
        and _parts_match(pattern[1:], parts[1:])
    )


def glob(root: Path, args: Glob, ctx: ToolContext | None = None) -> list[str]:
    where = resolve_path(root, args.root)
    pattern = [part for part in str(args.pattern).split("/") if part not in ("", ".")]
    found = (
        str(file)
        for file in walk_files(where, ctx)
        if _parts_match(pattern, file.relative_to(where).parts)
    )
    hits = list(islice(found, MAX_GLOB_HITS + 1))
    if len(hits) <= MAX_GLOB_HITS:
        return hits
    marker = f"… (more than {MAX_GLOB_HITS} files; narrow the pattern or root)"
    return [*hits[:MAX_GLOB_HITS], marker]


def grep(root: Path, args: Grep, ctx: ToolContext | None = None) -> list[str]:
    where = resolve_path(root, args.path)
    regex = _compiled(str(args.regex))
    found = (
        f"{file}:{number}: {line.strip()[:_MAX_HIT_CHARS]}"
        for file in walk_files(where, ctx)
        for number, line in enumerate(_lines_of(file), 1)
        if regex.search(line)
    )
    hits = list(islice(found, MAX_GREP_HITS))
    if len(hits) < MAX_GREP_HITS:
        return hits
    return [*hits, f"… (capped at {MAX_GREP_HITS} matches; narrow the pattern or path)"]


def _compiled(regex: str) -> re.Pattern[str]:
    try:
        return re.compile(regex)
    except re.error as error:
        raise ValueError(f"grep: invalid regex {regex!r}: {error}") from error


def _lines_of(file: Path) -> list[str]:
    try:
        return file.read_text(encoding="utf-8").splitlines()
    except (UnicodeDecodeError, OSError):
        return []


def edit_file(root: Path, args: EditFile, ctx: ToolContext | None = None) -> str:
    path = resolve_path(root, args.path)
    search, replacement = str(args.search), str(args.replace)
    text = path.read_text(encoding="utf-8")
    places = text.count(search)
    if places == 0:
        raise ValueError(f"edit_file: search text not found in {path}")
    if places > 1 and not as_boolean(args.replace_all):
        raise ValueError(
            f"edit_file: search text is not unique in {path} ({places} occurrences) — add "
            "surrounding context to match one place, or pass replace_all=true to change every "
            "occurrence"
        )
    path.write_text(text.replace(search, replacement), encoding="utf-8")
    return f"edited {path} ({places} replacement{'s' if places != 1 else ''})"


def write_file(root: Path, args: WriteFile, ctx: ToolContext | None = None) -> str:
    path, text = resolve_path(root, args.path), str(args.text)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return f"wrote {len(text)} bytes to {path}"
