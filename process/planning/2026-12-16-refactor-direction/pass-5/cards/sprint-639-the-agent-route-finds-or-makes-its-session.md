---
id: 639
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 639 — the agent route finds or makes its session

*Committed in substrate-ui.*

## scope

In `backend/sessions/routes_agent.py` the session a request names is made by one function, and the message of its turn by another. `agent_turn` reads its query, finds or makes the session, runs the turn and answers.

## prerequisites

- 419, 425, 428, 429 (change the imports)
- 447 (changes `turn_sync`), 569 (changes `catalog.create`)
- 617 (changes the test), 618 (an app always has its sessions)
- 638 (`answer_turn_refusal`; changes the two baselines)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `backend/sessions/routes_agent.py`, as card 429 leaves it
- `backend/sessions/routes_turn.py`, as card 638 leaves it
- `topologies/session/session_management/session_catalog/catalog.py`, `exceptions.py`
- `tests/test_server_agent_compat.py`

## signal contract

### Emits

- none — behavior-preserving. `TURN_ACCEPTED` is written with the three fields it has for this route.

### Consumes

- the files under `context_files`

### Invariants

- The route keeps its answers, codes and texts, and asks in the order of today: the name, the driver, the known session, the workspace.
- Two requests that make one name at once end in one session: the second takes the one that has the name.
- A refusal of the driver still names `_driver_for` as its cause, and one of the workspace `_new_workspace`.

## artifact contract

### Files created

- none

### Files modified

- `backend/sessions/routes_agent.py`, whole
- `tests/test_server_agent_compat.py`, one new test
- `scripts/baselines/names.json`, `scripts/complexity_baseline.json`

### Edits

1. **`tests/test_server_agent_compat.py`**, at the end of the file. It is made and run first, on the code of today:

```python


@pytest.mark.parametrize(
    ("query", "refusal"),
    [
        ("model=ollama", "model=ollama needs name=<ollama tag>"),
        (
            "model=nobody",
            "unknown model 'nobody'; one of: deterministic, ollama, claude, codex, cursor-agent",
        ),
        ("session=a%2Fb&model=nobody", "session must be one path component, got 'a/b'"),
        (
            "workspace=here",
            "workspace must be an absolute path (or start with ~), got 'here'",
        ),
    ],
)
def test_a_refused_request_is_told_why(
    app: server.App, base: tuple[str, Path], query: str, refusal: str
) -> None:
    assert call("POST", f"{base[0]}/api/agent?{query}") == (400, {"error": refusal})
    assert app.sessions.catalog.list_all() == []
```

```
uv run --project . python -m pytest tests/test_server_agent_compat.py -q -p no:cacheprovider
```

2. **`backend/sessions/routes_agent.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The /api/agent bridge: one turn on a session found or made by its name."""

from __future__ import annotations

import uuid
from functools import partial
from pathlib import Path

from signals_gen import Signal

from backend.exchange import Exchange
from backend.sessions.routes_turn import answer_turn_refusal
from backend.trace import TRACE
from topologies.session.events import UserMessage
from topologies.session.exceptions import StoppingError
from topologies.session.model_drivers.cli_catalog import KNOWN_CLI_ADAPTERS
from topologies.session.session_management import state_folders
from topologies.session.session_management.session_catalog.exceptions import NameCollisionError
from topologies.session.session_management.session_catalog.manifest import SessionManifest
from topologies.session.session_management.sessions import Sessions
from topologies.session.session_records.catalog import SAFE_RECORD_NAME
from topologies.session.turn_execution.exceptions import SessionEndedMidTurnError
from topologies.session.workspace_access.folder import resolve_workspace_argument

_DEFAULT_TASK = "Use the available tools to help."


def _new_workspace(exchange: Exchange, session_name: str, named_workspace: str) -> str | None:
    if not named_workspace:
        folder = session_name or f"adhoc-{uuid.uuid4().hex[:8]}"
        return str(state_folders.sessions_base() / folder)
    try:
        return resolve_workspace_argument(named_workspace)
    except ValueError as exc:
        exchange.error(400, str(exc))
        return None


def _driver_for(exchange: Exchange, query: dict[str, list[str]], model: str) -> str | None:
    if model == "ollama":
        driver = query.get("name", [""])[0]
        if not driver:
            exchange.error(400, "model=ollama needs name=<ollama tag>")
            return None
        return driver
    if model == "deterministic" or model in KNOWN_CLI_ADAPTERS:
        return model
    choices = ", ".join(["deterministic", "ollama", *sorted(KNOWN_CLI_ADAPTERS)])
    exchange.error(400, f"unknown model {model!r}; one of: {choices}")
    return None


def _made_session(sessions: Sessions, session_name: str, driver: str, workspace: str) -> str:
    session_id = f"s_{uuid.uuid4().hex[:24]}"
    Path(workspace).mkdir(parents=True, exist_ok=True)
    try:
        sessions.catalog.create(
            session_id=session_id,
            name=session_name or None,
            driver=driver,
            workspace=workspace,
            workspace_shape="flat",
            bundle=None,
            seed="",
        )
    except NameCollisionError as exc:
        return exc.existing_session_id
    return session_id


def _task_message(
    sessions: Sessions,
    session_id: str,
    task: str,
    _manifest: SessionManifest,
    _record_root: Path,
) -> UserMessage:
    turn_index = sessions.turn_queue.next_turn_index(session_id)
    TRACE.emit(
        Signal.TURN_ACCEPTED,
        {"session_id": session_id, "turn_index": turn_index, "attachments": 0},
    )
    return UserMessage(text=task, turn_index=turn_index, assembled_prompt="", slash_source="daemon")


def agent_turn(exchange: Exchange, query: dict[str, list[str]]) -> None:
    sessions = exchange.app.sessions
    session_name = query.get("session", [""])[0]
    if session_name and not SAFE_RECORD_NAME.match(session_name):
        exchange.error(400, f"session must be one path component, got {session_name!r}")
        return
    driver = _driver_for(exchange, query, query.get("model", ["deterministic"])[0].lower())
    if driver is None:
        return
    session_id = sessions.names.by_name(session_name) if session_name else None
    if session_id is None:
        workspace = _new_workspace(exchange, session_name, query.get("workspace", [""])[0])
        if workspace is None:
            return
        session_id = _made_session(sessions, session_name, driver, workspace)
    task = query.get("task", [_DEFAULT_TASK])[0]
    try:
        updated, record_root = sessions.dispatcher.turn_sync(
            session_id, resume_event_builder=partial(_task_message, sessions, session_id, task)
        )
    except (StoppingError, SessionEndedMidTurnError) as refusal:
        answer_turn_refusal(exchange, refusal)
        return
    except Exception as exc:  # noqa: BLE001 — any other fault of a turn is a 500 that names its type
        exchange.fault(exc)
        return
    exchange.json(
        {
            "ok": True,
            "session_id": updated.session_id,
            "record": str(record_root),
            "status": updated.status,
        }
    )
```

3. The baselines:

```
perl -ni -e 'print unless m{"substrate-ui/backend/sessions/routes_agent\.py"}' scripts/baselines/names.json
uv run --project . python scripts/check_complexity.py --prune
```

### Content assertions

- `sh -c '! grep -nE "\bcast\b|\bAny\b|^ +from " backend/sessions/routes_agent.py'`
- `sh -c '! grep -n "routes_agent.py" scripts/complexity_baseline.json scripts/baselines/names.json'`

### Command exit codes

- `uv run --project . ruff check backend/sessions tests/test_server_agent_compat.py` returns 0
- `uv run --project . ruff format --check backend/sessions tests/test_server_agent_compat.py` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115 backend/sessions/routes_agent.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check backend/sessions/routes_agent.py` returns 0
- `uv run --project . mypy server.py backend topologies command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_complexity.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python scripts/check_server_refs.py` returns 0
- `uv run --project . python -m pytest tests/test_server_agent_compat.py tests/test_server_session_turn.py tests/test_handler_dispatch.py tests/orchestration/test_modules_import_alone.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. `test_server_agent_compat.py` makes a session by its name, uses it again, and sends two requests for one name at once.

## rules

- 11: making a session and making its message are a function each.
- 16: the message has its type; two values typed `Any` and a cast go.
- 9: the import of `UserMessage` stands at the top.

## done criteria

`agent_turn` is under the limit of 10.

## notes

`parse_qs` gives no empty value, so a key of the query that is there has a value, and the second default after each key had no use.

The route answered 503 for an app without sessions. Card 618 makes the sessions with the app, so the branch goes.

`_driver_for` and `_new_workspace` still answer their own refusals, because the trace's `cause` names the function that answers.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file and its test, with the baselines.
