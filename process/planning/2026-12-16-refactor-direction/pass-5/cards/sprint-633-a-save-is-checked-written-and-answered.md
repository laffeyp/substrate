---
id: 633
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 633 — a save is checked, written and answered

*Committed in substrate-ui.*

## scope

In `backend/workspace/routes_write.py` the route of a save reads as four steps: what the body asks for, the file it names, the text there now, and the write with its record. Each step is a function that raises its refusal, and the route turns each refusal into its answer.

## prerequisites

- 419, 422, 423, 429, 430 (change the imports)
- 609 (`read_json_body` takes `capped` by name)
- 618 (an app always has its sessions)
- 628, 631

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `backend/workspace/routes_write.py`, as card 430 leaves it
- `backend/text_forms.py`, `backend/exchange.py`, `backend/trace.py`
- `topologies/session/events.py`, `FileWritten`
- `tests/test_file_routes_write.py`, `tests/test_file_written_route.py`, `tests/test_write_temp_hidden_467.py`

## signal contract

### Emits

- none — behavior-preserving. `FILE_WRITTEN` is written after a save and at no other time.

### Consumes

- the files under `context_files`

### Invariants

- Each refusal keeps its code and its text, and they are asked in the order of today: the session and its workspace, the body, the encoding, the path, the folder, the file as it was read, the new text, the record.
- The new bytes stand in a temporary file beside the target before the save is put on the record, and take the target's place after it. A save that fails leaves the target as it was and no temporary file.
- A save has no cap on its size.

## artifact contract

### Files created

- none

### Files modified

- `backend/workspace/routes_write.py`, whole
- `scripts/baselines/names.json`, `scripts/complexity_baseline.json`

### Edits

1. **`backend/workspace/routes_write.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The workspace's write routes: a save, and the record of a save the service host made."""

from __future__ import annotations

import contextlib
import hashlib
import os
import tempfile
from collections.abc import Iterator
from pathlib import Path
from typing import Any

from msgspec import Struct
from signals_gen import FileWrittenWritten, Signal
from substrate import RecordNotAtRestError

from backend.exchange import Exchange
from backend.text_forms import WRITE_CODECS, decode_as, encode_as, written_encoding
from backend.trace import TRACE
from backend.workspace.exceptions import WorkspaceConflictError
from backend.workspace.listing import WRITE_TEMP_PREFIX
from backend.workspace.read import file_sha256
from backend.workspace.routes_read import session_workspace_root
from topologies.session.events import FileWritten
from topologies.session.session_management.sessions import Sessions
from topologies.session.turn_execution.exceptions import TornRecordOnResumeError
from topologies.session.workspace_access.exceptions import WorkspaceEscapeError
from topologies.session.workspace_access.folder import workspace_target


class _Save(Struct, frozen=True):
    text: str
    view: str
    encoding: str
    base_sha256: object


def _asked_save(body: dict[str, Any]) -> _Save:
    text = body.get("text")
    if not isinstance(text, str):
        raise ValueError("body needs `text`, a string")
    encoding = str(body.get("encoding") or "utf-8")
    if encoding not in WRITE_CODECS:
        raise ValueError(f"encoding must be one of {', '.join(WRITE_CODECS)}")
    view = str(body.get("view") or "editor")
    return _Save(text=text, view=view, encoding=encoding, base_sha256=body.get("base_sha256"))


def _target_file(root: Path, rel: str) -> Path:
    target = workspace_target(root, rel)
    if not target.parent.is_dir():
        raise FileNotFoundError(f"no folder for {rel!r} in the workspace")
    if target.is_dir():
        raise WorkspaceEscapeError(f"{rel!r} is a folder")
    return target


def _current_text(target: Path, rel: str, save: _Save) -> tuple[str | None, bytes]:
    if not target.exists():
        return None, b""
    if save.base_sha256 is not None and save.base_sha256 != file_sha256(target):
        raise WorkspaceConflictError(f"{rel!r} changed since it was read")
    data = target.read_bytes()
    try:
        return decode_as(data, save.encoding), data
    except UnicodeDecodeError as exc:
        raise WorkspaceConflictError(f"{rel!r} is not {save.encoding} text") from exc


def _new_bytes(save: _Save, old_data: bytes) -> bytes:
    try:
        return encode_as(save.text, save.encoding, old_data)
    except UnicodeEncodeError as exc:
        raise ValueError(
            f"the text has a character {save.encoding} cannot hold: {exc.reason}"
        ) from exc


@contextlib.contextmanager
def _replacing(target: Path, data: bytes) -> Iterator[None]:
    descriptor, name = tempfile.mkstemp(dir=str(target.parent), prefix=WRITE_TEMP_PREFIX)
    try:
        with os.fdopen(descriptor, "wb") as file:
            file.write(data)
        yield
        os.replace(name, target)
    except BaseException:
        with contextlib.suppress(FileNotFoundError):
            os.unlink(name)
        raise


def _append_file_written(
    sessions: Sessions, session_id: str, written: FileWritten
) -> dict[str, Any]:
    try:
        return sessions.appender.append_event(session_id, written)
    except RecordNotAtRestError:
        return {"written": FileWrittenWritten.OFF_RECORD, "seq": None}


def _report_save(
    session_id: str, save: _Save, old_data: bytes | None, data: bytes, entry: dict[str, Any]
) -> None:
    TRACE.emit(
        Signal.FILE_WRITTEN,
        {
            "session_id": session_id,
            "bytes": len(data),
            "created": old_data is None,
            "written": FileWrittenWritten(entry["written"]),
            "seq": entry["seq"],
            "encoding": written_encoding(save.encoding, old_data or data),
        },
    )


def session_file_write(exchange: Exchange, session_id: str, query: dict[str, list[str]]) -> None:
    root = session_workspace_root(exchange, session_id)
    if root is None:
        return
    rel = query.get("path", [""])[0]
    try:
        save = _asked_save(exchange.read_json_body(capped=False))
        target = _target_file(root, rel)
        old_text, old_data = _current_text(target, rel, save)
        data = _new_bytes(save, old_data)
        path = str(target.relative_to(root.resolve(strict=True)))
        written = FileWritten(path=path, old_text=old_text, new_text=save.text, view=save.view)
        with _replacing(target, data):
            entry = _append_file_written(exchange.app.sessions, session_id, written)
    except TornRecordOnResumeError as exc:
        exchange.record_torn(str(exc))
        return
    except WorkspaceConflictError as exc:
        exchange.error(409, str(exc))
        return
    except ValueError as exc:
        exchange.error(400, str(exc))
        return
    except FileNotFoundError as exc:
        exchange.error(404, str(exc))
        return
    except TimeoutError as exc:
        exchange.error(503, f"the record was busy, so the file is unchanged: {exc}")
        return
    _report_save(session_id, save, None if old_text is None else old_data, data, entry)
    exchange.json(
        {
            "path": path,
            "size": len(data),
            "sha256": hashlib.sha256(data).hexdigest(),
            "written": entry["written"],
            "seq": entry["seq"],
        }
    )


def _told_save(body: dict[str, Any]) -> FileWritten:
    path, new_text, view = body.get("path"), body.get("new_text"), body.get("view")
    if not (isinstance(path, str) and isinstance(new_text, str) and isinstance(view, str)):
        raise ValueError("body needs `path`, `new_text` and `view`, strings")
    old_text = body.get("old_text")
    if not (old_text is None or isinstance(old_text, str)):
        raise ValueError("`old_text` is a string or null")
    return FileWritten(path=path, old_text=old_text, new_text=new_text, view=view)


def session_file_written(exchange: Exchange, session_id: str) -> None:
    sessions = exchange.app.sessions
    if sessions.catalog.get(session_id) is None:
        exchange.error(404, f"unknown session {session_id!r}")
        return
    try:
        written = _told_save(exchange.read_json_body(capped=False))
    except ValueError as exc:
        exchange.error(400, str(exc))
        return
    try:
        entry = _append_file_written(sessions, session_id, written)
    except TimeoutError as exc:
        exchange.error(503, f"the record was busy, so the file is unchanged: {exc}")
        return
    except TornRecordOnResumeError as exc:
        exchange.record_torn(str(exc))
        return
    exchange.json({"written": entry["written"], "seq": entry["seq"]})
```

2. The baselines:

```
perl -ni -e 'print unless m{"substrate-ui/backend/workspace/routes_write\.py"}' scripts/baselines/names.json
uv run --project . python scripts/check_complexity.py --prune
```

### Content assertions

- `grep -q 'prefix=WRITE_TEMP_PREFIX' backend/workspace/routes_write.py`
- `sh -c '! grep -nE "from None|^    from " backend/workspace/routes_write.py'`
- `sh -c '! grep -n "backend/workspace/routes_write.py" scripts/complexity_baseline.json scripts/baselines/names.json'`

### Command exit codes

- `uv run --project . ruff check backend/workspace` returns 0
- `uv run --project . ruff format --check backend/workspace` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115 backend/workspace/routes_write.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check backend/workspace/routes_write.py` returns 0
- `uv run --project . mypy server.py backend topologies command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_complexity.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python scripts/check_server_refs.py` returns 0
- `uv run --project . python -m pytest tests/test_file_routes_write.py tests/test_file_written_route.py tests/test_file_routes_guards.py tests/test_file_write_encodings_465.py tests/test_write_temp_hidden_467.py tests/test_workspace_write_387.py tests/test_no_size_limit_471.py tests/test_handler_dispatch.py tests/orchestration/test_modules_import_alone.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. `test_file_routes_write.py` pins every refusal of a save, the files after it and the trace over a served backend. `test_file_written_route.py` pins the second route.

## rules

- 11 and 14: what is asked, where it goes, what is there and what is written are a function each.
- 16: a save is a Struct, checked once where the body comes in, and what goes on the record is the event itself.
- 18: the write to the disk is one context manager, and the record is written inside it.
- 19: a refusal keeps the error it came from. Each class of refusal has its clause.

## done criteria

`session_file_write` is under the limit of 10 and holds no check of its own.

## notes

`except BaseException` stays, because a temporary file must go however the write ends, and the error goes on.

Both routes answered 503, and `_append_file_written` raised, for an app without sessions. Card 618 makes the sessions with the app, so the three branches go, and `_append_file_written` takes the sessions.

`FileWrittenWritten.OFF_RECORD` is the word `off_record`, so the answer's bytes are the same.

The import inside `_append_file_written` goes to the top.

The clause for `BodyTooLargeError` goes. The route reads its body with `capped=False`, and `read_json_body` raises that error only for a capped one, so nothing reached it (rule 11).

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file and one concept, with its baselines.
