---
id: 632
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 632 — the search routes answer with types

*Committed in substrate-ui.*

## scope

In `backend/workspace/routes_search.py` each route reads the typed answer it sends, so no value is cast. What a replace was asked to cover is a function that gives its word, and a posted search turns its body into a query in a function of its own. With its last caller gone, the list `workspace_files` wrote into goes from `listing.py`.

## prerequisites

- 422, 423, 430 (change the imports)
- 627, 630, 631

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `backend/workspace/routes_search.py`, as card 430 leaves it
- `backend/workspace/listing.py`, `search.py`, `routes_read.py`, as cards 627, 630 and 631 leave them
- `backend/exchange.py`, `read_json_body`
- `tests/test_file_routes_search.py`

## signal contract

### Emits

- none — behavior-preserving. `FILES_SEARCHED`, `FILES_LISTED_ALL`, `FILES_FOUND` and `FILES_REPLACE_PREPARED` are written when and with what they are today.

### Consumes

- the files under `context_files`

### Invariants

- Each of the five routes keeps its answer, its codes and its texts. A posted search answers a body that is too large with 400, and a replace answers one with 413.
- A refused body of a posted search names `session_search_posted` as its cause.
- A one-file replace whose path leaves the workspace is refused with 400.

## artifact contract

### Files created

- none

### Files modified

- `backend/workspace/routes_search.py`, whole
- `backend/workspace/listing.py`, three places
- `scripts/baselines/names.json`

### Edits

1. **`backend/workspace/routes_search.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The workspace's search routes: the search, the quick-open list, the find by name, and the
replace."""

from __future__ import annotations

from typing import Any

from signals_gen import FilesReplacePreparedScope, Signal

from backend.exceptions import BodyTooLargeError
from backend.exchange import Exchange
from backend.trace import TRACE
from backend.workspace.exceptions import SearchQueryError
from backend.workspace.listing import walk_workspace, workspace_find_names
from backend.workspace.routes_read import session_workspace_root
from backend.workspace.search import body_buffers, workspace_replace, workspace_search

_POSTED_SEARCH_KEYS = ("q", "regex", "case", "word", "include", "exclude")
_FLAG_WORDS = {True: "1", False: "0"}


def _is_on(query: dict[str, list[str]], key: str) -> bool:
    return query.get(key, ["0"])[0] == "1"


def session_search(
    exchange: Exchange,
    session_id: str,
    query: dict[str, list[str]],
    buffers: dict[str, str] | None = None,
) -> None:
    root = session_workspace_root(exchange, session_id)
    if root is None:
        return
    regex, word = _is_on(query, "regex"), _is_on(query, "word")
    try:
        answer = workspace_search(
            root,
            query.get("q", [""])[0],
            regex=regex,
            case=_is_on(query, "case"),
            word=word,
            include=query.get("include", [""])[0],
            exclude=query.get("exclude", [""])[0],
            buffers=buffers,
        )
    except SearchQueryError as exc:
        exchange.error(400, str(exc))
        return
    TRACE.emit(
        Signal.FILES_SEARCHED,
        {
            "session_id": session_id,
            "regex": regex,
            "word": word,
            "files": len(answer["files"]),
            "lines": answer["lines"],
            "matches": answer["matches"],
            "truncated": answer["truncated"],
            "buffers": answer["buffers"],
            "unreadable": answer["unreadable"],
            "names": len(answer["names"]),
        },
    )
    exchange.json(answer)


def _query_of(body: dict[str, Any]) -> dict[str, list[str]]:
    return {
        key: [_FLAG_WORDS[value] if isinstance(value, bool) else str(value)]
        for key, value in body.items()
        if key in _POSTED_SEARCH_KEYS
    }


def session_search_posted(exchange: Exchange, session_id: str) -> None:
    try:
        body = exchange.read_json_body()
    except ValueError as exc:
        exchange.error(400, str(exc))
        return
    session_search(exchange, session_id, _query_of(body), body_buffers(body))


def session_files_list(exchange: Exchange, session_id: str) -> None:
    root = session_workspace_root(exchange, session_id)
    if root is None:
        return
    walked = walk_workspace(root)
    TRACE.emit(
        Signal.FILES_LISTED_ALL,
        {
            "session_id": session_id,
            "files": len(walked.files),
            "truncated": walked.truncated,
            "unreadable": walked.unreadable,
        },
    )
    exchange.json(walked)


def session_find_names(exchange: Exchange, session_id: str, query: dict[str, list[str]]) -> None:
    root = session_workspace_root(exchange, session_id)
    if root is None:
        return
    name, fuzzy = query.get("q", [""])[0], _is_on(query, "fuzzy")
    answer = workspace_find_names(root, name, fuzzy=fuzzy)
    TRACE.emit(
        Signal.FILES_FOUND,
        {
            "session_id": session_id,
            "fuzzy": fuzzy,
            "name_length": len(name),
            "files": len(answer["files"]),
            "folders": len(answer["folders"]),
            "truncated": answer["truncated"],
            "unreadable": answer["unreadable"],
        },
    )
    exchange.json(answer)


def _replace_scope(body: dict[str, Any]) -> FilesReplacePreparedScope:
    if body.get("index") is not None:
        return FilesReplacePreparedScope.ONE
    if body.get("path"):
        return FilesReplacePreparedScope.FILE
    return FilesReplacePreparedScope.ALL


def session_search_replace(exchange: Exchange, session_id: str) -> None:
    root = session_workspace_root(exchange, session_id)
    if root is None:
        return
    try:
        body = exchange.read_json_body()
        line, index = body.get("line"), body.get("index")
        answer = workspace_replace(
            root,
            str(body.get("q") or ""),
            str(body.get("replace") or ""),
            regex=body.get("regex") is True,
            case=body.get("case") is True,
            word=body.get("word") is True,
            include=str(body.get("include") or ""),
            exclude=str(body.get("exclude") or ""),
            path=str(body["path"]) if body.get("path") else None,
            line=line if isinstance(line, int) else None,
            index=index if isinstance(index, int) else None,
            buffers=body_buffers(body),
        )
    except BodyTooLargeError as exc:
        exchange.error(413, str(exc))
        return
    except ValueError as exc:
        exchange.error(400, str(exc))
        return
    TRACE.emit(
        Signal.FILES_REPLACE_PREPARED,
        {
            "session_id": session_id,
            "scope": _replace_scope(body),
            "files": len(answer["files"]),
            "replaced": answer["replaced"],
        },
    )
    exchange.json(answer)
```

2. **`backend/workspace/listing.py`**, as card 627 leaves it. Nothing hands `workspace_files` a list to write into now. Old:

```python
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
```

New:

```python
def walk_workspace(root: Path, include: str = "", exclude: str = "") -> WalkedFiles:
    walk = _Walk(include, exclude)
    walk.visit(root.resolve(strict=True), "", [])
    return WalkedFiles(sorted(walk.files), walk.truncated, walk.unreadable)


def workspace_files(root: Path, include: str = "", exclude: str = "") -> tuple[list[str], bool]:
    walked = walk_workspace(root, include, exclude)
    return walked.files, walked.truncated
```

In `_Walk`, the folders are counted and not listed. Old:

```python
        self.unreadable: list[str] = []
```

New:

```python
        self.unreadable = 0
```

Old:

```python
            self.unreadable.append(place)
```

New:

```python
            self.unreadable += 1
```

3. The baseline:

```
perl -ni -e 'print unless m{"substrate-ui/backend/workspace/routes_search\.py"}' scripts/baselines/names.json
```

### Content assertions

- `sh -c '! grep -nE "\bcast\b" backend/workspace/routes_search.py'`
- `sh -c '! grep -n "backend/workspace/routes_search.py" scripts/baselines/names.json'`

### Command exit codes

- `uv run --project . ruff check backend/workspace` returns 0
- `uv run --project . ruff format --check backend/workspace` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115 backend/workspace/routes_search.py backend/workspace/listing.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check backend/workspace/routes_search.py backend/workspace/listing.py` returns 0
- `uv run --project . mypy server.py backend topologies command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_complexity.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python scripts/check_server_refs.py` returns 0
- `uv run --project . python -m pytest tests/test_file_routes_search.py tests/test_file_routes_listing.py tests/test_file_routes_guards.py tests/test_session_search_434.py tests/test_session_search_435.py tests/test_session_search_436.py tests/test_session_search_442.py tests/test_files_list_441.py tests/test_tree_find_437.py tests/test_write_temp_hidden_467.py tests/test_handler_dispatch.py tests/orchestration/test_modules_import_alone.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. `test_file_routes_search.py` pins the five routes' answers, refusals, causes and trace over a served backend.

## rules

- 14: guard clauses say the scope, in place of one `if` inside another. `workspace_files` answers and writes into no argument.
- 16: each answer has its type, and five casts go.
- 11: a body is turned into a query in one place.

## done criteria

`routes_search.py` casts nothing.

## notes

`SearchQueryError`, `WorkspaceEscapeError` and `BodyTooLargeError` are each a `ValueError`. Where two of them were answered alike, one clause answers both. `BodyTooLargeError` keeps its own clause in the replace.

`_POSTED_SEARCH_KEYS` holds the keys of the request, so `q` keeps its name there.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files and one concept, with the baseline.
