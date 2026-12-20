---
id: 630
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 630 — a search and a replace have types

*Committed in substrate-ui.*

## scope

In `backend/workspace/search.py` the answers of a search and of a replace have types. What a search has found is kept by one class, which knows its own limit. A replacement is expanded part by part, and a line's matches are replaced by a function that writes no name outside it.

## prerequisites

- 423 (the import of `SearchQueryError`)
- 627 (`folders_above`, `walk_workspace`)
- 629 (changes `scripts/baselines/names.json`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `backend/workspace/search.py`, as card 423 leaves it
- `backend/workspace/listing.py`, as card 627 leaves it
- `tests/test_session_search_434.py`, `test_session_search_435.py`, `test_session_search_436.py`, `test_session_search_442.py`
- `harness/file_service_parity.ts`, `PYTHON_SEARCH` and `PYTHON_PATTERNS`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `workspace_search`, `workspace_replace`, `search_regex`, `utf16_index` and `body_buffers` keep their names, arguments and answers, key for key and in the order of today, and `json.dumps` takes them.
- A search gives 2,000 lines, 1,000 characters of a line and 500 names at most. `WORKSPACE_SEARCH_MAX_LINES` is read when a search runs, because a test replaces it.
- The path of a one-file replace is held inside the workspace before the file is read.

## artifact contract

### Files created

- none

### Files modified

- `backend/workspace/search.py`, whole
- `scripts/baselines/names.json`

### Edits

1. **`backend/workspace/search.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Searching the workspace's files by text and by name, and the replace that follows a search."""

from __future__ import annotations

import hashlib
import re
from collections.abc import Callable
from functools import partial
from operator import itemgetter
from pathlib import Path
from typing import Any, TypedDict

from msgspec import Struct

from backend.workspace.exceptions import SearchQueryError
from backend.workspace.listing import folders_above, walk_workspace, workspace_files
from topologies.session.workspace_access.folder import workspace_target

WORKSPACE_SEARCH_MAX_LINES = 2000
WORKSPACE_SEARCH_MAX_TEXT = 1000
WORKSPACE_SEARCH_MAX_NAMES = 500

LineFound = TypedDict("LineFound", {"line": int, "text": str, "ranges": list[list[int]]})
FileFound = TypedDict("FileFound", {"path": str, "lines": list[LineFound]})
NameFound = TypedDict("NameFound", {"path": str, "kind": str, "ranges": list[list[int]]})
SearchAnswer = TypedDict(
    "SearchAnswer",
    {
        "names": list[NameFound],
        "files": list[FileFound],
        "lines": int,
        "matches": int,
        "truncated": bool,
        "buffers": int,
        "unreadable": int,
    },
)
ReplacedFile = TypedDict(
    "ReplacedFile",
    {
        "path": str,
        "text": str,
        "before": str,
        "sha256": str,
        "replaced": int,
        "buffer": bool,
    },
)
ReplaceAnswer = TypedDict("ReplaceAnswer", {"files": list[ReplacedFile], "replaced": int})


class _FileText(Struct, frozen=True):
    text: str
    sha256: str


def _read_text(path: Path) -> _FileText | None:
    try:
        data = path.read_bytes()
    except OSError:
        return None
    if b"\x00" in data:
        return None
    try:
        return _FileText(data.decode("utf-8"), hashlib.sha256(data).hexdigest())
    except UnicodeDecodeError:
        return None


def _text_to_replace(base: Path, path: str, buffers: dict[str, str]) -> _FileText | None:
    on_disk = _read_text(base / path)
    if path not in buffers:
        return on_disk
    return _FileText(buffers[path], on_disk.sha256 if on_disk is not None else "")


def _word_edge(letter: str) -> str:
    return "\\b" if re.match(r"\w", letter) else ""


def search_regex(query: str, *, regex: bool, case: bool, word: bool) -> re.Pattern[str]:
    pattern = query if regex else re.escape(query)
    if word:
        pattern = f"{_word_edge(query[:1])}(?:{pattern}){_word_edge(query[-1:])}"
    try:
        return re.compile(pattern, 0 if case else re.IGNORECASE)
    except re.error as exc:
        raise SearchQueryError(str(exc)) from exc


def utf16_index(text: str, index: int) -> int:
    return index if text.isascii() else len(text[:index].encode("utf-16-le")) // 2


def _lines(text: str) -> list[tuple[str, str]]:
    *ended, last = text.split("\n")
    lines = [(line[:-1], "\r\n") if line.endswith("\r") else (line, "\n") for line in ended]
    return [*lines, (last, "")]


def _matches(text: str, pattern: re.Pattern[str]) -> list[re.Match[str]]:
    return [match for match in pattern.finditer(text) if match.end() > match.start()]


def _ranges(text: str, matches: list[re.Match[str]]) -> list[list[int]]:
    return [[utf16_index(text, match.start()), utf16_index(text, match.end())] for match in matches]


def _line_found(number: int, line: str, matches: list[re.Match[str]]) -> LineFound:
    text = line[:WORKSPACE_SEARCH_MAX_TEXT]
    end = utf16_index(line, len(text))
    shown = [place for place in _ranges(line, matches) if place[0] < end]
    return {"line": number, "text": text, "ranges": shown}


class _Findings:
    def __init__(self, *, truncated: bool) -> None:
        self.files: list[FileFound] = []
        self.lines = 0
        self.matches = 0
        self.truncated = truncated

    def is_full(self) -> bool:
        return self.truncated and self.lines == WORKSPACE_SEARCH_MAX_LINES

    def add(self, path: str, text: str, pattern: re.Pattern[str]) -> None:
        found: list[LineFound] = []
        for number, (line, _ending) in enumerate(_lines(text), 1):
            matches = _matches(line, pattern)
            if not matches:
                continue
            if self.lines == WORKSPACE_SEARCH_MAX_LINES:
                self.truncated = True
                break
            found.append(_line_found(number, line, matches))
            self.lines += 1
            self.matches += len(matches)
        if found:
            self.files.append({"path": path, "lines": found})


def _name_matches(paths: list[str], pattern: re.Pattern[str]) -> list[NameFound]:
    folders = sorted({folder for path in paths for folder in folders_above(path)})
    ranked: list[tuple[tuple[bool, int, str], NameFound]] = []
    for path, kind in [*((path, "dir") for path in folders), *((path, "file") for path in paths)]:
        matches = _matches(path, pattern)
        if not matches:
            continue
        only_above = matches[-1].start() <= path.rfind("/")
        found: NameFound = {"path": path, "kind": kind, "ranges": _ranges(path, matches)}
        ranked.append(((only_above, len(path), path), found))
    ranked.sort(key=itemgetter(0))
    return [found for _rank, found in ranked[:WORKSPACE_SEARCH_MAX_NAMES]]


def workspace_search(
    root: Path,
    query: str,
    *,
    regex: bool,
    case: bool,
    word: bool = False,
    include: str = "",
    exclude: str = "",
    buffers: dict[str, str] | None = None,
) -> SearchAnswer:
    if not query:
        return {
            "names": [],
            "files": [],
            "lines": 0,
            "matches": 0,
            "truncated": False,
            "buffers": 0,
            "unreadable": 0,
        }
    buffers = buffers or {}
    pattern = search_regex(query, regex=regex, case=case, word=word)
    walked = walk_workspace(root, include, exclude)
    base = root.resolve(strict=True)
    findings = _Findings(truncated=walked.truncated)
    from_buffers = 0
    for path in walked.files:
        from_buffers += path in buffers
        shown = _FileText(buffers[path], "") if path in buffers else _read_text(base / path)
        if shown is None:
            continue
        findings.add(path, shown.text, pattern)
        if findings.is_full():
            break
    return {
        "names": _name_matches(walked.files, pattern),
        "files": findings.files,
        "lines": findings.lines,
        "matches": findings.matches,
        "truncated": findings.truncated,
        "buffers": from_buffers,
        "unreadable": walked.unreadable,
    }


_ESCAPES = {"$$": "$", "\\n": "\n", "\\t": "\t", "\\\\": "\\"}


def _numbered_group(template: str, at: int, match: re.Match[str]) -> tuple[str, int]:
    digits, groups = template[at + 1 : at + 3], match.re.groups
    number = int(digits) if digits.isdigit() and int(digits) <= groups else int(digits[:1])
    if not 0 < number <= groups:
        return "$", 1
    return match.group(number) or "", 1 + len(str(number))


def _named_group(template: str, at: int, match: re.Match[str]) -> tuple[str, int]:
    name, closed, _rest = template[at + 2 :].partition(">")
    if not closed or name not in match.re.groupindex:
        return "$", 1
    return match.group(name) or "", 3 + len(name)


def _expanded_part(template: str, at: int, match: re.Match[str]) -> tuple[str, int]:
    pair = template[at : at + 2]
    if pair[:1] == "$" and pair[1:].isdigit():
        return _numbered_group(template, at, match)
    if pair == "$<":
        return _named_group(template, at, match)
    if pair == "$&":
        return match.group(0), 2
    if pair in _ESCAPES:
        return _ESCAPES[pair], 2
    return template[at], 1


def _expand_replacement(template: str, match: re.Match[str]) -> str:
    parts: list[str] = []
    at = 0
    while at < len(template):
        text, width = _expanded_part(template, at, match)
        parts.append(text)
        at += width
    return "".join(parts)


def _replaced_line(
    line: str, pattern: re.Pattern[str], replace: Callable[[re.Match[str]], str], index: int | None
) -> tuple[str, int]:
    matches = _matches(line, pattern)
    chosen = [match for place, match in enumerate(matches) if index is None or place == index]
    parts: list[str] = []
    at = 0
    for match in chosen:
        parts += [line[at : match.start()], replace(match)]
        at = match.end()
    return "".join([*parts, line[at:]]), len(chosen)


def _replaced(
    text: str,
    pattern: re.Pattern[str],
    replace: Callable[[re.Match[str]], str],
    *,
    line: int | None,
    index: int | None,
) -> tuple[str, int]:
    parts: list[str] = []
    total = 0
    for number, (body, ending) in enumerate(_lines(text), 1):
        if line is None or number == line:
            body, replaced = _replaced_line(body, pattern, replace, index)
            total += replaced
        parts.append(body + ending)
    return "".join(parts), total


def _replaced_paths(root: Path, path: str | None, include: str, exclude: str) -> list[str]:
    if path is None:
        return workspace_files(root, include, exclude)[0]
    workspace_target(root, path)
    return [path]


def workspace_replace(
    root: Path,
    query: str,
    replacement: str,
    *,
    regex: bool,
    case: bool,
    word: bool = False,
    include: str = "",
    exclude: str = "",
    path: str | None = None,
    line: int | None = None,
    index: int | None = None,
    buffers: dict[str, str] | None = None,
) -> ReplaceAnswer:
    buffers = buffers or {}
    pattern = search_regex(query, regex=regex, case=case, word=word)
    replace = partial(_expand_replacement, replacement) if regex else lambda _match: replacement
    base = root.resolve(strict=True)
    files: list[ReplacedFile] = []
    for name in _replaced_paths(root, path, include, exclude):
        shown = _text_to_replace(base, name, buffers)
        if shown is None:
            continue
        text, replaced = _replaced(shown.text, pattern, replace, line=line, index=index)
        if replaced:
            files.append(
                {
                    "path": name,
                    "text": text,
                    "before": shown.text,
                    "sha256": shown.sha256,
                    "replaced": replaced,
                    "buffer": name in buffers,
                }
            )
    return {"files": files, "replaced": sum(file["replaced"] for file in files)}


def body_buffers(body: dict[str, Any]) -> dict[str, str]:
    listed = body.get("buffers")
    if not isinstance(listed, dict):
        return {}
    return {str(path): text for path, text in listed.items() if isinstance(text, str)}
```

2. The baseline:

```
perl -ni -e 'print unless m{"substrate-ui/backend/workspace/search\.py"}' scripts/baselines/names.json
```

### Content assertions

- `sh -c '! grep -nE "nonlocal|dict\[str, object\]" backend/workspace/search.py'`
- `sh -c '! grep -n "backend/workspace/search.py" scripts/baselines/names.json'`
- The two versions replace alike. The old module is read from the commit before this one, so this runs before the commit:

```
git show HEAD:backend/workspace/search.py > "$TMPDIR/search_before.py"
uv run --project . python - "$TMPDIR" <<'PY'
import random
import re
import sys
from pathlib import Path

sys.path.insert(0, sys.argv[1])
import search_before

from backend.workspace import search

folder = Path(sys.argv[1]) / "replace"
folder.mkdir(exist_ok=True)
file = folder / "a.txt"
draw = random.Random(5)
queries = [r"(a)(b)?", r"(?P<x>a+)|b*", r"a*", r"(a)|(b)|(c)", "(a)" * 2 + "(b)?" * 10]
for _ in range(20_000):
    file.write_text("".join(draw.choice("aabc\n\r é") for _ in range(draw.randint(0, 14))), newline="")
    template = "".join(draw.choice("$$&<>x1203\\nt\\ab") for _ in range(draw.randint(0, 8)))
    asked = {
        "regex": draw.random() < 0.7,
        "case": draw.random() < 0.5,
        "path": "a.txt",
        "line": draw.choice([None, None, 1, 2, 0, -1]),
        "index": draw.choice([None, None, 0, 1, -1]),
        "buffers": draw.choice([None, {"a.txt": "aab\nab"}]),
    }
    query = draw.choice(queries) if asked["regex"] else draw.choice(["a", "ab", "\r"])
    now = search.workspace_replace(folder, query, template, **asked)
    assert now == search_before.workspace_replace(folder, query, template, **asked), asked
    wanted = {"regex": asked["regex"], "case": asked["case"], "buffers": asked["buffers"]}
    now = search.workspace_search(folder, query, **wanted)
    assert now == search_before.workspace_search(folder, query, **wanted), query
PY
```

### Command exit codes

- `uv run --project . ruff check backend/workspace` returns 0
- `uv run --project . ruff format --check backend/workspace` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115 backend/workspace/search.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check backend/workspace/search.py` returns 0
- `uv run --project . mypy server.py backend topologies command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_complexity.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python scripts/check_server_refs.py` returns 0
- `uv run --project . python -m pytest tests/test_session_search_434.py tests/test_session_search_435.py tests/test_session_search_436.py tests/test_session_search_442.py tests/test_no_size_limit_471.py tests/test_file_routes_search.py tests/orchestration/test_modules_import_alone.py -q -p no:cacheprovider` returns 0
- `env FILE_PARITY_ONLY=search UV_PYTHON=3.14.4 UV_PROJECT_ENVIRONMENT=/tmp/python314 npx tsx harness/file_service_parity.ts` returns 0

## observation contract

None; the card changes no behavior. `test_file_routes_search.py` pins the answers of the two routes over a served backend. `harness/file_service_parity.ts` compares both functions with the service host's on the same files and on random patterns.

## rules

- 16: seven types in place of `dict[str, object]`, and a file's text with its digest in place of a pair.
- 15: `_Findings` counts what it holds and says when it is full.
- 11 and 13: the parts a replacement can have are one function each, and the fixed ones are a table.
- 12: `_matches` is the one place an empty match is dropped.
- 19: the error of a query names the one it came from.

## done criteria

No function of `search.py` writes a name of the function around it, and no reader of its answers needs a cast.

## notes

A search reads no file from the disk that has an unsaved buffer. A replace does, for the digest the save compares.

The types are written as calls, as in card 627.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file and one concept, with its baseline.
