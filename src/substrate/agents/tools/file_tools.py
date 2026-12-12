# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey

from __future__ import annotations

import re
from pathlib import Path
from typing import Annotated, Any

from msgspec import Meta, Struct

from substrate.agents.tools.tool import (
    ToolCancelled,
    ToolContext,
    as_boolean,
    positive_integer,
    resolve_path,
)

MAX_READ_LINES = 2000  # read_file window cap — paginated, never a silent mid-content cut
_MAX_LINE_CHARS = 2000  # a single line longer than this is elided (defangs minified files)
MAX_GREP_HITS = 100  # grep match cap — reported when hit, never a silent drop
# glob result cap — the model reads the ToolResult, so a huge match set would flood its context
# and bloat the record
MAX_GLOB_HITS = 200


class ReadFile(Struct, frozen=True):
    """read_file's arguments, in the order of the recorded positional list. `Meta(ge=1)` states the
    bound for the model-facing schema only; the body keeps `positive_integer`, which owns the error
    text (the seam builds the Struct without validating)."""

    path: str
    offset: Annotated[int, Meta(ge=1)] = 1
    limit: Annotated[int, Meta(ge=1)] = MAX_READ_LINES


class ListDir(Struct, frozen=True):
    """list_dir's arguments, in the order of the recorded positional list."""

    path: str


class Glob(Struct, frozen=True):
    """glob's arguments, in the order of the recorded positional list. An absent `root` is the
    workspace root (`resolve_path(root, ".")` is the workspace root)."""

    pattern: str
    root: str = "."


class Grep(Struct, frozen=True):
    """grep's arguments, in the order of the recorded positional list. An absent `path` is the
    workspace root (`resolve_path(root, ".")` is the workspace root)."""

    regex: str
    path: str = "."


class EditFile(Struct, frozen=True):
    """edit_file's arguments, in the order of the recorded positional list. `replace_all` is typed
    `bool` for the model-facing schema only; the body keeps `as_boolean`, because a small model
    stringifies it ("false") and the seam builds the Struct without validating."""

    path: str
    search: str
    replace: str
    replace_all: bool = False


class WriteFile(Struct, frozen=True):
    """write_file's arguments, in the order of the recorded positional list."""

    path: str
    text: str


def read_file(root: Path, args: ReadFile, ctx: ToolContext | None = None) -> str:
    # canonical `read`: line-numbered ("<n>\t<line>") so the model can cite and edit precise lines,
    # with an optional 1-based `offset` line and a `limit` count. No silent byte truncation — when
    # the window doesn't reach EOF, a trailing marker says how to page the rest (old code cut at
    # 8000 chars mid-content and said nothing).
    path = resolve_path(root, args.path)
    offset = positive_integer(args.offset, "offset", 1)
    limit = positive_integer(args.limit, "limit", MAX_READ_LINES)
    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines:
        # an empty read must say so — a bare "" reads as "the read failed" to the model, which then
        # retries or gives up. An explicit marker is unambiguous (Claude Code does the same).
        return "(file is empty)"
    start = max(offset, 1)
    window = lines[start - 1 : start - 1 + max(limit, 0)]
    if not window:
        # an out-of-range offset (past EOF) or limit<=0 yields an EMPTY window — which without this
        # would return a bare "" (the same ambiguity the empty-file marker kills) or a pagination
        # marker pointing back to the same offset (a re-page loop). Say what actually happened.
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
    """Every file under `where`, lazily, in a stable sorted order, stopping when the call is
    cancelled. glob sorted the whole match set and grep sorted `rglob("*")` before
    capping, so a model's `glob("**/*", "/")` walked the entire disk; and the walk ran in a worker
    thread the interrupt could not reach. This walks one directory at a time and checks the
    cancel event `run_tool` sets on interrupt (registered through `ctx.on_cancel`). Symlinked dirs
    are not followed (no cycles); unreadable dirs are skipped."""
    import os
    import threading

    stop = threading.Event()
    if ctx is not None:
        ctx.on_cancel(stop.set)
    if where.is_file():
        yield where
        return
    for dirpath, dirnames, filenames in os.walk(where, followlinks=False):
        if stop.is_set():
            raise ToolCancelled("cancelled")
        dirnames.sort()
        for name in sorted(filenames):
            yield Path(dirpath) / name


def _glob_parts_match(pat: list[str], parts: tuple[str, ...]) -> bool:
    """`pathlib` glob semantics on path segments: `**` spans zero or more directories, every
    other segment is an fnmatch pattern (dotfiles included, as `Path.glob` includes them)."""
    import fnmatch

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
    # canonical `glob`: fast pattern file-find (e.g. "**/*.py"), CAPPED. Uncapped, a match over a
    # big tree ("**/*.py" in a repo) returns 100s of KB, which the model then reads as context and
    # the record stores whole. Cap + report instead; the walk stops at the cap (), so the
    # cost is bounded by the hits, not the tree.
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
    # canonical `grep`: a real REGEX, not a substring test. An invalid pattern is a typed failure
    # the model reads, not a crash. Files walked in sorted order so the hit list is stable across
    # runs.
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
    # the primary code tool across all three agents: a surgical search/replace, not a full rewrite
    # (aider EditBlock / Cline edit_file). Canonical `str_replace` semantics: replace EXACTLY ONE
    # occurrence — error on 0 OR >1. A first-occurrence replace silently edits the WRONG region when
    # `search` is not unique (the `y = 1` corrupting `y = 1234` class); rejecting is the fix the
    # swebench applier already made (KIT_DIARY #15). A missing/ambiguous search is a typed failure,
    # not a crash and not a silent mis-splice.
    path, search, replace = resolve_path(root, args.path), str(args.search), str(args.replace)
    replace_all = as_boolean(args.replace_all)
    text = path.read_text(encoding="utf-8")
    n = text.count(search)
    if n == 0:
        raise ValueError(f"edit_file: search text not found in {path}")
    if n > 1 and not replace_all:
        # default stays UNIQUE-or-error (guards the `y = 1` corrupting `y = 1234` mis-splice class);
        # replace_all is the explicit opt-out for a deliberate rename-everywhere (Claude Code
        # parity).
        raise ValueError(
            f"edit_file: search text is not unique in {path} ({n} occurrences) — add surrounding "
            "context to match one place, or pass replace_all=true to change every occurrence"
        )
    path.write_text(text.replace(search, replace), encoding="utf-8")
    return f"edited {path} ({n} replacement{'s' if n != 1 else ''})"


def write_file(root: Path, args: WriteFile, ctx: ToolContext | None = None) -> str:
    path = resolve_path(root, args.path)
    path.parent.mkdir(parents=True, exist_ok=True)  # a nested path in a fresh workspace just works
    path.write_text(str(args.text), encoding="utf-8")
    return f"wrote {len(str(args.text))} bytes to {path}"
