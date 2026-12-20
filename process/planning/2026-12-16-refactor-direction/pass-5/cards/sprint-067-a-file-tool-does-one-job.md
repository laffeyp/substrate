---
id: 067
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 067 — each file tool does one job

## scope

In `src/substrate_tools/file_tools.py` numbering a line, reading a file's lines for a search and compiling the pattern are functions of their own, `glob` and `grep` take their hits from a lazy walk, and the walk says that it gives paths.

## prerequisites

- 062 (types the helpers it calls)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate_tools/file_tools.py`
- `src/substrate_tools/utils.py`, as card 062 leaves it
- `tests/fixtures/tool_args/read_family.json`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The public names and their signatures stay, but for the return type of `walk_files`.
- Every answer, marker, cap and refusal keeps its text, and the walk stops at the same file.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate_tools/file_tools.py`

### Edits

Line numbers are those of the file at `de6c351f`; card 061 changes only the name of the package.

Lines 7–23. Old:

```python
import fnmatch
import os
import re
import threading
from pathlib import Path
from typing import Annotated, Any

from msgspec import Meta, Struct

from substrate_tools.exceptions import ToolCancelledError
from substrate_tools.tool import ToolContext
from substrate_tools.utils import as_boolean, positive_integer, resolve_path

MAX_READ_LINES = 2000
_MAX_LINE_CHARS = 2000
MAX_GREP_HITS = 100
MAX_GLOB_HITS = 200
```

New:

```python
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
```

Lines 58–171, from `def read_file` to the end. New:

```python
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
```

### Content assertions

- `sh -c '! grep -nw "Any" src/substrate_tools/file_tools.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate_tools/file_tools.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,E722,BLE001,S110,B904,SIM115 src/substrate_tools/file_tools.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate_tools/file_tools.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate_tools` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/substrate_tools tests/topologies/tool_loop tests/test_structure.py` returns 0

## observation contract

None; the recorded tables of the seven file tools are the check.

## rules

- 12: `itertools.islice` counts the hits; both tools counted them by hand.
- 14: each tool reads as its steps. The unreadable file is passed over in `_lines_of`, around the read alone.
- 16: the walk gives `Iterator[Path]`; it said `Any`.

## done criteria

No function nests deeper than a loop and a test.

## notes

A search passes over a file it cannot read as text, as it did: a tree holds images and sockets, and a search is not refused for them.

`Path.full_match`, which reads `**`, came with Python 3.13; the package supports 3.12, so `_parts_match` stays.

`write_file` says "bytes" and counts characters. Its text is in the recorded table, so it does not change here.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
