---
id: 627
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 627 — the walk of a workspace is a class

*Committed in substrate-ui.*

## scope

In `backend/workspace/listing.py` the walk of a workspace's files is a class whose methods each make one decision, the translation of a glob is a table of its parts, and each answer has a type. No boolean is given by place.

## prerequisites

- 423 (the errors stand in `exceptions.py`)
- 602

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `backend/workspace/listing.py`, as card 423 leaves it
- `backend/workspace/exceptions.py`, `backend/workspace/search.py`, `backend/workspace/routes_search.py`
- `topologies/session/workspace_access/folder.py`
- `tests/test_session_search_435.py`, `tests/test_tree_find_437.py`, `tests/test_files_list_441.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `workspace_list`, `workspace_files` and `workspace_find_names` keep their names, their arguments and their answers, key for key and in the order of today.
- The walk stops at 50,000 files. It never follows a link, and it looks into no folder a rule ignores.
- `WORKSPACE_FIND_MAX_FILES` is read when a find runs, because a test replaces it.

## artifact contract

### Files created

- none

### Files modified

- `backend/workspace/listing.py`, whole
- `tests/test_session_search_435.py`, one test
- `scripts/baselines/names.json`, `scripts/complexity_baseline.json`; `WORKING_AGREEMENT.md`, one row

### Edits

1. **`backend/workspace/listing.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""What a workspace folder holds: one folder's entries, every file the ignore rules leave, and the
names a query finds."""

from __future__ import annotations

import os
import re
from pathlib import Path
from typing import TypedDict

from msgspec import Struct

from backend.workspace.exceptions import SearchQueryError
from topologies.session.workspace_access.folder import workspace_target

WRITE_TEMP_PREFIX = ".substrate-write-"

WORKSPACE_SKIP_NAMES = frozenset({".git", ".svn", ".hg", ".jj", ".DS_Store", "Thumbs.db"})
WORKSPACE_SKIP_DIRS = frozenset({"node_modules", "bower_components"})
WORKSPACE_IGNORE_FILES = (".gitignore", ".ignore")
WORKSPACE_WALK_MAX_FILES = 50_000
WORKSPACE_FIND_MAX_FILES = 512

FolderEntry = TypedDict("FolderEntry", {"name": str, "kind": str, "size": int, "modified": float})
FolderListing = TypedDict("FolderListing", {"dir": str, "entries": list[FolderEntry]})
NamesFound = TypedDict(
    "NamesFound",
    {"files": list[str], "folders": list[str], "truncated": bool, "unreadable": int},
)


def _folder_entry(child: Path) -> FolderEntry:
    facts = child.lstat()
    kind = "link" if child.is_symlink() else "dir" if child.is_dir() else "file"
    return {"name": child.name, "kind": kind, "size": facts.st_size, "modified": facts.st_mtime}


def _folders_first(entry: FolderEntry) -> tuple[bool, str, str]:
    return entry["kind"] != "dir", entry["name"].lower(), entry["name"]


def workspace_list(root: Path, rel: str) -> FolderListing:
    target = workspace_target(root, rel or ".")
    if not target.is_dir():
        raise NotADirectoryError(f"{rel!r} is not a directory")
    entries = [
        _folder_entry(child)
        for child in target.iterdir()
        if not child.name.startswith(WRITE_TEMP_PREFIX)
    ]
    entries.sort(key=_folders_first)
    base = root.resolve(strict=True)
    return {"dir": str(target.relative_to(base)) if target != base else "", "entries": entries}


_GLOB_PART = re.compile(
    r"\*\*/|\*\*|\*|\?|\[(?P<negation>[!^]?)(?P<members>[^\]]*)\]|\\(?P<escaped>.)|.", re.DOTALL
)
_WILDCARDS = {"**/": "(?:.*/)?", "**": ".*", "*": "[^/]*", "?": "[^/]"}


def _part_regex(part: re.Match[str]) -> str:
    whole, negation, members, escaped = part.group(0, "negation", "members", "escaped")
    if whole in _WILDCARDS:
        return _WILDCARDS[whole]
    if members is None:
        return re.escape(escaped or whole)
    return "[" + ("^" if negation else "") + members.replace("\\", "\\\\") + "]"


class _Glob:
    def __init__(self, line: str, base: str) -> None:
        self.negate = line.startswith("!")
        pattern = line.removeprefix("!")
        if pattern.startswith(("\\!", "\\#")):
            pattern = pattern[1:]
        self._folders_only = pattern.endswith("/")
        pattern = pattern.rstrip("/")
        self._anchored = "/" in pattern
        self._base = base
        self._regex = re.compile(_GLOB_PART.sub(_part_regex, pattern.lstrip("/")), re.DOTALL)

    def matches(self, path: str, *, is_folder: bool) -> bool:
        if self._folders_only and not is_folder:
            return False
        if self._base:
            if not path.startswith(self._base + "/"):
                return False
            path = path[len(self._base) + 1 :]
        return bool(self._regex.fullmatch(path if self._anchored else path.rsplit("/", 1)[-1]))


def _ignore_lines(folder: Path) -> list[str]:
    lines: list[str] = []
    for name in WORKSPACE_IGNORE_FILES:
        try:
            lines += (folder / name).read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError:
            continue
    return [line if line.endswith("\\ ") else line.rstrip() for line in lines]


def _ignore_rules(folder: Path, base: str) -> list[_Glob]:
    rules: list[_Glob] = []
    for line in _ignore_lines(folder):
        if not line or line.startswith("#"):
            continue
        try:
            rules.append(_Glob(line, base))
        except re.error:
            continue
    return rules


def _ignored(rules: list[_Glob], path: str, *, is_folder: bool) -> bool:
    last = next((rule for rule in reversed(rules) if rule.matches(path, is_folder=is_folder)), None)
    return last is not None and not last.negate


def _globs(listed: str) -> list[_Glob]:
    globs: list[_Glob] = []
    for part in listed.split(","):
        pattern = part.strip()
        if pattern.startswith("./"):
            pattern = "/" + pattern[2:]
        if not pattern:
            continue
        try:
            globs.append(_Glob(pattern, ""))
        except re.error as exc:
            raise SearchQueryError(f"glob {pattern!r}: {exc}") from exc
    return globs


def folders_above(path: str) -> list[str]:
    parts = path.split("/")
    return ["/".join(parts[:count]) for count in range(1, len(parts))]


class _Walk:
    def __init__(self, include: str, exclude: str) -> None:
        self._include, self._exclude = _globs(include), _globs(exclude)
        self.files: list[str] = []
        self.unreadable: list[str] = []
        self.truncated = False

    def visit(self, folder: Path, place: str, rules: list[_Glob]) -> None:
        rules = rules + _ignore_rules(folder, place)
        try:
            entries = sorted(os.scandir(folder), key=lambda entry: entry.name)
        except OSError:
            self.unreadable.append(place)
            return
        for entry in entries:
            if self.truncated:
                return
            path = f"{place}/{entry.name}" if place else entry.name
            if self._passes_over(entry, path, rules):
                continue
            if entry.is_dir(follow_symlinks=False):
                self.visit(Path(entry.path), path, rules)
            elif entry.is_file(follow_symlinks=False) and self._includes(path):
                self._add(path)

    def _passes_over(self, entry: os.DirEntry[str], path: str, rules: list[_Glob]) -> bool:
        if entry.name in WORKSPACE_SKIP_NAMES or entry.name.startswith(WRITE_TEMP_PREFIX):
            return True
        if entry.is_symlink():
            return True
        is_folder = entry.is_dir(follow_symlinks=False)
        if is_folder and entry.name in WORKSPACE_SKIP_DIRS:
            return True
        return _ignored(rules, path, is_folder=is_folder) or any(
            glob.matches(path, is_folder=is_folder) for glob in self._exclude
        )

    def _includes(self, path: str) -> bool:
        if not self._include:
            return True
        return any(
            glob.matches(path, is_folder=False)
            or any(glob.matches(folder, is_folder=True) for folder in folders_above(path))
            for glob in self._include
        )

    def _add(self, path: str) -> None:
        if len(self.files) == WORKSPACE_WALK_MAX_FILES:
            self.truncated = True
        else:
            self.files.append(path)


class WalkedFiles(Struct, frozen=True):
    files: list[str]
    truncated: bool
    unreadable: int


def _walk(root: Path, include: str, exclude: str) -> _Walk:
    walk = _Walk(include, exclude)
    walk.visit(root.resolve(strict=True), "", [])
    return walk


def walk_workspace(root: Path, include: str = "", exclude: str = "") -> WalkedFiles:
    walk = _walk(root, include, exclude)
    return WalkedFiles(sorted(walk.files), walk.truncated, len(walk.unreadable))


def workspace_files(
    root: Path, include: str = "", exclude: str = "", unreadable: list[str] | None = None
) -> tuple[list[str], bool]:
    walk = _walk(root, include, exclude)
    if unreadable is not None:
        unreadable += walk.unreadable
    return sorted(walk.files), walk.truncated


def _name_regex(query: str, *, fuzzy: bool) -> re.Pattern[str]:
    letters = [re.escape(letter) for letter in query.lower()]
    return re.compile((".*" if fuzzy else "").join(letters))


def workspace_find_names(root: Path, query: str, *, fuzzy: bool) -> NamesFound:
    if not query:
        return {"files": [], "folders": [], "truncated": False, "unreadable": 0}
    wanted = _name_regex(query, fuzzy=fuzzy)

    def is_found(path: str) -> bool:
        return wanted.search(path.rsplit("/", 1)[-1].lower()) is not None

    walked = walk_workspace(root)
    files = [path for path in walked.files if is_found(path)]
    folders = {folder for path in walked.files for folder in folders_above(path)}
    return {
        "files": files[:WORKSPACE_FIND_MAX_FILES],
        "folders": sorted(folder for folder in folders if is_found(folder)),
        "truncated": walked.truncated or len(files) > WORKSPACE_FIND_MAX_FILES,
        "unreadable": walked.unreadable,
    }
```

2. **`tests/test_session_search_435.py`**, in `test_gitignore_globs`. Old:

```python
    g = _Glob("**/gen/*.ts", "")
    assert (
        g.matches("gen/a.ts", False)
        and g.matches("x/y/gen/a.ts", False)
        and not g.matches("gen/sub/a.ts", False)
    )
    d = _Glob("out/", "pkg")
    assert (
        d.matches("pkg/out", True)
        and d.matches("pkg/x/out", True)
        and not d.matches("pkg/out", False)
        and not d.matches("out", True)
    )
    assert _Glob("[!a]bc", "").matches("xbc", False) and not _Glob("[!a]bc", "").matches(
        "abc", False
    )
```

New:

```python
    generated = _Glob("**/gen/*.ts", "")
    assert generated.matches("gen/a.ts", is_folder=False)
    assert generated.matches("x/y/gen/a.ts", is_folder=False)
    assert not generated.matches("gen/sub/a.ts", is_folder=False)
    built = _Glob("out/", "pkg")
    assert built.matches("pkg/out", is_folder=True)
    assert built.matches("pkg/x/out", is_folder=True)
    assert not built.matches("pkg/out", is_folder=False)
    assert not built.matches("out", is_folder=True)
    not_a = _Glob("[!a]bc", "")
    assert not_a.matches("xbc", is_folder=False)
    assert not not_a.matches("abc", is_folder=False)
```

3. The format and the baselines:

```
uv run --project . ruff format backend/workspace/listing.py
perl -ni -e 'print unless m{"substrate-ui/backend/workspace/listing\.py"}' scripts/baselines/names.json
uv run --project . python scripts/check_complexity.py --prune
```

4. **`WORKING_AGREEMENT.md`**, the row of `backend/workspace/listing.py`. Old:

```
`WORKSPACE_FIND_MAX_FILES`, `workspace_find_names`,
```

New:

```
`WORKSPACE_FIND_MAX_FILES`, `workspace_find_names`, `folders_above`, `walk_workspace`, which gives `WalkedFiles`,
```

### Content assertions

- `sh -c '! grep -nE "nonlocal|while " backend/workspace/listing.py'`
- `sh -c '! grep -n "backend/workspace/listing.py" scripts/complexity_baseline.json scripts/baselines/names.json'`
- The globs the two versions read alike. The old function is read from the commit before this one, so this runs before the commit:

```
git show HEAD:backend/workspace/listing.py > "$TMPDIR/listing_before.py"
uv run --project . python - "$TMPDIR/listing_before.py" <<'PY'
import random
import runpy
import sys

from backend.workspace import listing

before = runpy.run_path(sys.argv[1])["_glob_regex"]
draw = random.Random(7)
for _ in range(100_000):
    glob = "".join(draw.choice("**?[]!^\\/ab.\n-") for _ in range(draw.randint(0, 9)))
    assert listing._GLOB_PART.sub(listing._part_regex, glob) == before(glob), repr(glob)
PY
```

### Command exit codes

- `uv run --project . ruff check backend/workspace tests/test_session_search_435.py` returns 0
- `uv run --project . ruff format --check backend/workspace tests/test_session_search_435.py` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115 backend/workspace/listing.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check backend/workspace/listing.py` returns 0
- `uv run --project . mypy server.py backend topologies command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_complexity.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python scripts/check_server_refs.py` returns 0
- `uv run --project . python -m pytest tests/test_session_search_434.py tests/test_session_search_435.py tests/test_session_search_436.py tests/test_session_search_442.py tests/test_tree_find_437.py tests/test_files_list_441.py tests/test_workspace_files_348.py tests/test_write_temp_hidden_467.py tests/test_file_routes_listing.py tests/test_file_routes_search.py tests/orchestration/test_modules_import_alone.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. `test_file_routes_listing.py` and `test_file_routes_search.py` pin the answers of the routes over a served backend. `npm run test:file-parity`, which compares them with the service host's, runs at the close of the pass.

## rules

- 13: the parts of a glob and what each becomes are a table, read by one pattern.
- 14: `is_folder` is given by its name. Each method of the walk makes one decision. `walk_workspace` gives the count of the folders it could not read, where `workspace_files` writes them into a list it is handed. The search takes the new form in 630, the routes in 632, and 632 takes the argument away.
- 16: an entry, a listing and a find have types. The answers are dicts as before, so their JSON is the same.
- 12: `folders_above` is the one place a path's folders are listed; card 630 uses it in the search.
- 19: the error of a glob names the one it came from.

## done criteria

No function of `listing.py` is over the limit of 10, and the walk reads as a list of what it passes over.

## notes

The types are written `TypedDict("FolderListing", {...})`. vulture reports each field of the class form as an unused variable, and does not report this one.

`_ignored` took the last rule that matches by going through them all. It goes from the last to the first and stops at the first match, which is the same rule.

A find stopped adding files at the cap and went on for the folders. It takes the first 512 of the files found, which are the same, in the same order.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files and one concept, with the baselines.
