---
id: 631
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 631 — the read routes answer with types

*Committed in substrate-ui.*

## scope

In `backend/workspace/routes_read.py` each route reads the typed answer it sends, so no value is cast. The route that gave a folder's entries or a file's text by a word finds the one it was asked for in a table, and the two diffs are answered by a function each.

## prerequisites

- 422, 430 (change the imports)
- 618 (an app always has its sessions)
- 627, 628, 629 (give the types)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `backend/workspace/routes_read.py`, as card 430 leaves it
- `backend/workspace/listing.py`, `read.py`, `git.py`, as cards 627, 628 and 629 leave them
- `backend/exchange.py`, `client_hung_up` and `begin_stream`; `backend/trace.py`, `call_site`
- `backend/handler.py`, the routes of a session's files
- `tests/test_workspace_watch_349.py`, `tests/test_daemon_descriptor_bound.py`

## signal contract

### Emits

- none — behavior-preserving. `FILES_WATCH_OPENED`, `FILES_WATCH_CLOSED`, `FILE_BYTES_READ`, `FILE_LINES_READ`, `FILES_LISTED`, `FILE_READ` and `DIFF_READ` are written when and with what they are today.

### Consumes

- the files under `context_files`

### Invariants

- Each of the five routes keeps its answer, its codes and its texts, and a refusal names the route's function as its cause.
- A path that leaves the workspace is refused with 400 by each route.
- The watch looks twice a second at 20,000 files at most, sends a ping after 15 seconds without a change, and ends when the client hangs up.

## artifact contract

### Files created

- none

### Files modified

- `backend/workspace/routes_read.py`, whole
- `scripts/baselines/names.json`

### Edits

1. **`backend/workspace/routes_read.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The workspace's read routes: a file's bytes and lines, the folder listing, the git diff, and the
change watch."""

from __future__ import annotations

import contextlib
import os
import time
from collections.abc import Callable
from pathlib import Path

import msgspec
from signals_gen import DiffReadBase, Signal

from backend.exchange import Exchange
from backend.text_forms import FILE_READ_ENCODING
from backend.trace import TRACE
from backend.workspace.git import workspace_diff, workspace_hunks
from backend.workspace.listing import WRITE_TEMP_PREFIX, workspace_list
from backend.workspace.read import (
    LINES_MAX,
    WORKSPACE_BYTES_MAX,
    workspace_bytes,
    workspace_lines,
    workspace_read,
)
from topologies.session.workspace_access.exceptions import WorkspaceEscapeError
from topologies.session.workspace_access.folder import resolve_workspace_argument

WATCH_MAX_FILES = 20_000
WATCH_POLL_S = 0.5
_WATCH_PING_S = 15.0


def _workspace_snapshot(
    root: Path, max_files: int = WATCH_MAX_FILES
) -> tuple[dict[str, tuple[int, int]], bool]:
    base = root.resolve(strict=True)
    files: dict[str, tuple[int, int]] = {}
    for folder, folder_names, file_names in os.walk(base, followlinks=False):
        inside = sorted(name for name in folder_names if name != ".git")
        links = [name for name in inside if (Path(folder) / name).is_symlink()]
        folder_names[:] = [name for name in inside if name not in links]
        for name in sorted([*file_names, *links]):
            if name.startswith(WRITE_TEMP_PREFIX):
                continue
            path = Path(folder) / name
            try:
                facts = path.lstat()
            except OSError:
                continue
            files[path.relative_to(base).as_posix()] = (facts.st_mtime_ns, facts.st_size)
            if len(files) >= max_files:
                return files, True
    return files, False


def _workspace_changes(
    before: dict[str, tuple[int, int]], after: dict[str, tuple[int, int]]
) -> list[dict[str, str]]:
    changes = {path: "created" for path in after.keys() - before.keys()}
    changes |= {path: "deleted" for path in before.keys() - after.keys()}
    changes |= {
        path: "modified" for path in after.keys() & before.keys() if after[path] != before[path]
    }
    return [{"path": path, "change": changes[path]} for path in sorted(changes)]


def session_workspace_root(exchange: Exchange, session_id: str) -> Path | None:
    manifest = exchange.app.sessions.catalog.get(session_id)
    if manifest is None:
        exchange.error(404, f"unknown session {session_id!r}")
        return None
    named = str(manifest.workspace or "")
    if not named:
        exchange.error(404, f"session {session_id!r} has no workspace")
        return None
    root = Path(resolve_workspace_argument(named) if named.startswith("~") else named)
    if not root.is_dir():
        exchange.error(404, f"the workspace {named!r} does not exist")
        return None
    return root


def _send_frame(exchange: Exchange, frame: bytes) -> None:
    exchange.wfile.write(frame)
    exchange.wfile.flush()


def session_files_watch(exchange: Exchange, session_id: str) -> None:
    root = session_workspace_root(exchange, session_id)
    if root is None:
        return
    exchange.begin_stream()
    before, truncated = _workspace_snapshot(root)
    opened = {"files": len(before), "truncated": truncated}
    TRACE.emit(Signal.FILES_WATCH_OPENED, {"session_id": session_id, **opened})
    sent = 0
    with contextlib.suppress(OSError):
        _send_frame(exchange, b"event: ready\ndata: " + msgspec.json.encode(opened) + b"\n\n")
        last_write = time.monotonic()
        while True:
            time.sleep(WATCH_POLL_S)
            if exchange.client_hung_up():
                break
            after, _ = _workspace_snapshot(root)
            changes = _workspace_changes(before, after)
            before = after
            if changes:
                body = msgspec.json.encode({"changes": changes})
                _send_frame(exchange, b"data: " + body + b"\n\n")
                sent += 1
                last_write = time.monotonic()
            elif time.monotonic() - last_write >= _WATCH_PING_S:
                _send_frame(exchange, b": ping\n\n")
                last_write = time.monotonic()
    TRACE.emit(Signal.FILES_WATCH_CLOSED, {"session_id": session_id, "change_events": sent})


def session_bytes(exchange: Exchange, session_id: str, query: dict[str, list[str]]) -> None:
    root = session_workspace_root(exchange, session_id)
    if root is None:
        return
    try:
        offset = int(query.get("offset", ["0"])[0])
        length = int(query.get("length", [str(WORKSPACE_BYTES_MAX)])[0])
        answer = workspace_bytes(root, query.get("path", [""])[0], offset, length)
    except ValueError as exc:
        exchange.error(400, str(exc))
        return
    except (FileNotFoundError, NotADirectoryError) as exc:
        exchange.error(404, str(exc))
        return
    TRACE.emit(
        Signal.FILE_BYTES_READ,
        {"session_id": session_id, "offset": offset, "length": answer["length"]},
    )
    exchange.json(answer)


def session_lines(exchange: Exchange, session_id: str, query: dict[str, list[str]]) -> None:
    root = session_workspace_root(exchange, session_id)
    if root is None:
        return
    try:
        first = int(query.get("from", ["0"])[0])
        count = int(query.get("count", [str(LINES_MAX)])[0])
        answer = workspace_lines(root, query.get("path", [""])[0], first, count)
    except ValueError as exc:
        exchange.error(400, str(exc))
        return
    except (FileNotFoundError, NotADirectoryError) as exc:
        exchange.error(404, str(exc))
        return
    TRACE.emit(
        Signal.FILE_LINES_READ,
        {"session_id": session_id, "from": answer["from"], "count": len(answer["lines"])},
    )
    exchange.json(answer)


def _answer_listing(
    exchange: Exchange, session_id: str, root: Path, query: dict[str, list[str]]
) -> None:
    listing = workspace_list(root, query.get("dir", [""])[0])
    TRACE.emit(Signal.FILES_LISTED, {"session_id": session_id, "entries": len(listing["entries"])})
    exchange.json(listing)


def _answer_file(
    exchange: Exchange, session_id: str, root: Path, query: dict[str, list[str]]
) -> None:
    as_latin1 = query.get("as", [""])[0] == "latin-1"
    file = workspace_read(root, query.get("path", [""])[0], as_latin1=as_latin1)
    TRACE.emit(
        Signal.FILE_READ,
        {
            "session_id": session_id,
            "bytes": file["size"],
            "encoding": FILE_READ_ENCODING[file["encoding"]],
        },
    )
    exchange.json(file)


_READ_ANSWERS: dict[str, Callable[[Exchange, str, Path, dict[str, list[str]]], None]] = {
    "files": _answer_listing,
    "file": _answer_file,
}


def session_files(
    exchange: Exchange, session_id: str, what: str, query: dict[str, list[str]]
) -> None:
    root = session_workspace_root(exchange, session_id)
    if root is None:
        return
    try:
        _READ_ANSWERS[what](exchange, session_id, root, query)
    except WorkspaceEscapeError as exc:
        exchange.error(400, str(exc))
    except (FileNotFoundError, NotADirectoryError) as exc:
        exchange.error(404, str(exc))


def _answer_diff(exchange: Exchange, session_id: str, root: Path) -> None:
    diff = workspace_diff(root)
    read = {"session_id": session_id, "base": diff["base"], "files": len(diff["files"])}
    if diff["base"] == DiffReadBase.REPOSITORIES:
        read["repositories"] = len(diff["repos"])
    TRACE.emit(Signal.DIFF_READ, read)
    exchange.json(diff)


def session_diff(exchange: Exchange, session_id: str, query: dict[str, list[str]]) -> None:
    root = session_workspace_root(exchange, session_id)
    if root is None:
        return
    path = query.get("path", [""])[0]
    if not path:
        _answer_diff(exchange, session_id, root)
        return
    try:
        one = workspace_hunks(root, path)
    except WorkspaceEscapeError as exc:
        exchange.error(400, str(exc))
        return
    TRACE.emit(
        Signal.DIFF_READ,
        {
            "session_id": session_id,
            "base": one["base"],
            "files": 1 if one["hunks"] else 0,
            "hunks": len(one["hunks"]),
        },
    )
    exchange.json(one)
```

2. The baseline:

```
perl -ni -e 'print unless m{"substrate-ui/backend/workspace/routes_read\.py"}' scripts/baselines/names.json
```

### Content assertions

- `sh -c '! grep -nE "\bcast\b|\bAny\b" backend/workspace/routes_read.py'`
- `sh -c '! grep -n "backend/workspace/routes_read.py" scripts/baselines/names.json'`
- The words the handler gives are the words of the table: `grep -qF '(files|file)' backend/handler.py`

### Command exit codes

- `uv run --project . ruff check backend/workspace` returns 0
- `uv run --project . ruff format --check backend/workspace` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115 backend/workspace/routes_read.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check backend/workspace/routes_read.py` returns 0
- `uv run --project . mypy server.py backend topologies command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_complexity.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python scripts/check_server_refs.py` returns 0
- `uv run --project . python -m pytest tests/test_file_routes_guards.py tests/test_file_routes_read.py tests/test_file_routes_listing.py tests/test_file_routes_diff.py tests/test_workspace_watch_349.py tests/test_write_temp_hidden_467.py tests/test_daemon_descriptor_bound.py tests/test_handler_dispatch.py tests/orchestration/test_modules_import_alone.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. The tests of the file routes read each answer, each refusal and the trace over a served backend. `test_workspace_watch_349.py` opens a watch, changes a file and reads the frame.

## rules

- 12: the watch asks `Exchange.client_hung_up`, which asks what the route asked for itself.
- 13: what a session's `files` or `file` is read with is a table.
- 16: each answer has its type, and five casts go.
- 11: the diff of the workspace and the diff of one file are answered apart.

## done criteria

`routes_read.py` casts nothing, and each route asks, reports and answers.

## notes

`WorkspaceEscapeError` is a `ValueError`, and both were answered alike. One clause answers them.

Two faults of the watch are nearer to what happened now. When the workspace went between the look at its folder and the first snapshot, `sent` had no value yet, and the fault that was reported was an `UnboundLocalError`; it is the `FileNotFoundError` itself now. When the socket raised at the question whether the client is there, the watch ended and still does.

The same frame is written by `routes_events.py` and the driver routes in their own way. `Exchange` has no method for it, and the form names none.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file and one concept, with its baseline.
