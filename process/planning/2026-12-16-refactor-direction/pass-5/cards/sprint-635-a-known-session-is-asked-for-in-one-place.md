---
id: 635
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 635 — a known session is asked for in one place

*Committed in substrate-ui.*

## scope

The five routes of `backend/sessions/routes_work.py` ask one function whether the session is known. `backend/sessions/routes_catalog.py` reads its page from the query in one function, names its exchange in full, and keeps its helper to itself. Neither has a branch for an app without sessions.

## prerequisites

- 419 (changes the imports of `routes_catalog.py`)
- 572, 580 (change what `routes_catalog.py` calls)
- 618 (an app always has its sessions)
- 634 (changes `scripts/baselines/names.json`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `backend/sessions/routes_catalog.py`, as card 419 leaves it
- `backend/sessions/routes_work.py`
- `backend/trace.py`, `call_site`
- `tests/test_server_session_list.py`, `tests/test_session_tasks_endpoints_105.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Each of the eleven routes keeps its answer, its codes and its texts.
- Each refusal names the route's own function as its cause. `sessions_by_workspace` is pinned by a test.
- A page is 50 sessions unless the query says another number, and 1 to 500.

## artifact contract

### Files created

- none

### Files modified

- `backend/sessions/routes_catalog.py`, `backend/sessions/routes_work.py`, each whole
- `scripts/baselines/names.json`

### Edits

1. **`backend/sessions/routes_catalog.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The session catalog: the session list, one session, a session by name, and the workspaces."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any
from urllib.parse import parse_qs, urlparse

from backend.exchange import Exchange
from topologies.session.session_management.session_catalog.status_buckets import (
    STATUS_ORDER,
    by_workspace,
    sessions_by_status,
)
from topologies.session.session_vocabulary.controls import Control
from topologies.session.workspace_access.recent_workspaces import (
    recent_workspaces,
    remember_workspace,
)

if TYPE_CHECKING:
    from backend.app_state import App

_PAGE_MAX = 500


def _session_rows(app: App) -> list[dict[str, Any]]:
    listed = sessions_by_status(app.sessions.catalog.list_all())
    return [row for status in STATUS_ORDER for row in listed[status]]


def session_list(exchange: Exchange) -> None:
    exchange.json(sessions_by_status(exchange.app.sessions.catalog.list_all()))


def session_get(exchange: Exchange, session_id: str) -> None:
    sessions = exchange.app.sessions
    manifest = sessions.catalog.get(session_id)
    if manifest is None:
        exchange.error(404, f"not found: /api/session/{session_id}")
        return
    exchange.json(
        {
            "session_id": manifest.session_id,
            "name": manifest.name,
            "driver": manifest.driver,
            "workspace": manifest.workspace,
            "workspace_shape": manifest.workspace_shape,
            "bundle": manifest.bundle,
            Control.LENGTH: manifest.length,
            Control.TONE: manifest.tone,
            Control.HANDOFF: manifest.handoff,
            "language": manifest.language,
            "record": manifest.record_root,
            "created_at": manifest.created_at,
            "status": manifest.status,
            "role": manifest.role,
            "driver_params": manifest.driver_params,
            "tools": manifest.tools,
            "next_turn_index": sessions.turn_queue.next_turn_index(session_id),
        }
    )


def session_by_name(exchange: Exchange, name: str) -> None:
    session_id = exchange.app.sessions.names.by_name(name)
    if session_id is None:
        exchange.error(404, f"unknown session name: {name!r}")
        return
    exchange.json({"session_id": session_id, "name": name})


def workspace_add(exchange: Exchange) -> None:
    try:
        body = exchange.read_json_body()
    except ValueError as exc:
        exchange.error(400, str(exc))
        return
    path = body.get("path")
    if not isinstance(path, str) or not path:
        exchange.error(400, "workspace add: {path: string} required")
        return
    remember_workspace(path)
    exchange.json({"ok": True, "workspaces": recent_workspaces(_session_rows(exchange.app))})


def workspaces_list(exchange: Exchange) -> None:
    exchange.json(recent_workspaces(_session_rows(exchange.app)))


def _page(query: dict[str, list[str]]) -> tuple[int, int]:
    try:
        offset, limit = int(query.get("offset", ["0"])[0]), int(query.get("limit", ["50"])[0])
    except ValueError as exc:
        raise ValueError("offset and limit must be integers") from exc
    return max(0, offset), max(1, min(_PAGE_MAX, limit))


def sessions_by_workspace(exchange: Exchange) -> None:
    query = parse_qs(urlparse(exchange.path).query)
    workspace = query.get("path", [""])[0].strip()
    if not workspace:
        exchange.error(400, "path=<workspace> required")
        return
    try:
        offset, limit = _page(query)
    except ValueError as exc:
        exchange.error(400, str(exc))
        return
    manifests = exchange.app.sessions.catalog.list_all()
    exchange.json(by_workspace(manifests, workspace, offset, limit))
```

2. **`backend/sessions/routes_work.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""A session's background work: its tasks, its runs and its delegate children, and their stops."""

from __future__ import annotations

from backend.exchange import Exchange


def _is_known(exchange: Exchange, session_id: str) -> bool:
    return exchange.app.sessions.catalog.get(session_id) is not None


def session_tasks(exchange: Exchange, session_id: str) -> None:
    if not _is_known(exchange, session_id):
        exchange.error(404, f"unknown session {session_id!r}")
        return
    exchange.json({"tasks": exchange.app.background_work.task_rows(session_id)})


def session_task_stop(exchange: Exchange, session_id: str, task_id: str) -> None:
    if not _is_known(exchange, session_id):
        exchange.error(404, f"unknown session {session_id!r}")
        return
    try:
        row = exchange.app.background_work.stop_task(session_id, task_id)
    except KeyError:
        exchange.error(404, f"unknown task {task_id!r} in session {session_id!r}")
        return
    exchange.json(row)


def session_children(exchange: Exchange, session_id: str) -> None:
    if not _is_known(exchange, session_id):
        exchange.error(404, f"unknown session {session_id!r}")
        return
    manifests = exchange.app.sessions.catalog.list_all()
    exchange.json({"children": exchange.app.background_work.child_rows(manifests, session_id)})


def session_runs(exchange: Exchange, session_id: str) -> None:
    if not _is_known(exchange, session_id):
        exchange.error(404, f"unknown session {session_id!r}")
        return
    exchange.json({"runs": exchange.app.background_work.run_rows(session_id)})


def session_run_stop(exchange: Exchange, session_id: str, run_id: str) -> None:
    if not _is_known(exchange, session_id):
        exchange.error(404, f"unknown session {session_id!r}")
        return
    try:
        rows = exchange.app.background_work.stop_run(session_id, run_id)
    except KeyError:
        exchange.error(404, f"unknown run {run_id!r} in session {session_id!r}")
        return
    exchange.json({"runs": rows})
```

3. The baseline:

```
perl -ni -e 'print unless m{"substrate-ui/backend/sessions/routes_(catalog|work)\.py"}' scripts/baselines/names.json
```

### Content assertions

- `sh -c 'test "$(grep -c "catalog.get(session_id)" backend/sessions/routes_work.py)" -eq 1'`
- `sh -c '! grep -nE "routes_(catalog|work)\.py" scripts/baselines/names.json'`

### Command exit codes

- `uv run --project . ruff check backend/sessions` returns 0
- `uv run --project . ruff format --check backend/sessions` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115 backend/sessions/routes_catalog.py backend/sessions/routes_work.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check backend/sessions/routes_catalog.py backend/sessions/routes_work.py` returns 0
- `uv run --project . mypy server.py backend topologies command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python scripts/check_server_refs.py` returns 0
- `uv run --project . python -m pytest tests/test_server_session_list.py tests/test_server_session_by_name.py tests/test_workspaces_route.py tests/test_session_tasks_endpoints_105.py tests/test_server_session_create.py tests/test_server_session_create_tools.py tests/test_server_session_driver_params.py tests/test_handler_dispatch.py tests/orchestration/test_modules_import_alone.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. The tests ask each route over a served backend.

## rules

- 11 and 12: whether a session is known is asked in one function, not five.
- 14: each route is its guards and then its answer.
- 18: `_page` takes a query and gives two numbers.

## done criteria

Each route of the two files reads its session once.

## notes

A helper that answers the refusal itself would put its own name in `API_REFUSED.cause`, where the route's name stands today. So each route answers for itself.

The routes answered 503, 404 or an empty list for an app without sessions. Card 618 makes the sessions with the app, so those branches go.

`driver_params` and `tools` were copied into a dict and a list before they were encoded. The encoder writes a mapping and a tuple as the same JSON.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files.
