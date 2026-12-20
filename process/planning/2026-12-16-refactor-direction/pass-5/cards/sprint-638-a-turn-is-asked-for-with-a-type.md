---
id: 638
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 638 — a turn is asked for with a type

*Committed in substrate-ui.*

## scope

In `backend/sessions/routes_turn.py` the body of a turn is read once into a Struct, one function for each field that can be refused. The message of the turn is made by a function of the module. A new test pins every refusal of the body, and the fault of a body that cannot be read.

## prerequisites

- 415, 419, 425, 429 (change the imports)
- 447, 462 (change `turn_sync` and `resolve_attachments`)
- 501 (changes the driver command)
- 601 (`tests/test_observation_tool.py` names `backend/`)
- 617, 618 (an app always has its sessions, and so has the fixture's)
- 637 (changes `scripts/baselines/names.json`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `backend/sessions/routes_turn.py`, as card 501 leaves it
- `backend/trace.py`, `call_site` and `fault_where`
- `topologies/session/session_inputs/attachments.py`, as card 462 leaves it
- `topologies/session/child_session_delegation/delegate_tool.py`, `prefix_context_slice`
- `topologies/session/turn_execution/dispatcher.py`, as card 447 leaves it
- `tests/test_server_signals.py`, `tests/test_observation_tool.py`

## signal contract

### Emits

- none — behavior-preserving. `TURN_ACCEPTED` is written when the turn has its lock, with its four fields.

### Consumes

- the files under `context_files`

### Invariants

- Every refusal keeps its code and its text, and the fields are checked in the order of today: the text, the context, the skill, the driver command, the attachments. A refused turn takes no place in the queue.
- A body that cannot be read off the socket is a fault, 500 and `SERVER_FAULTED`. An attachment that cannot be read is a refusal, 400.
- A refusal and a fault name `session_turn`. A turn refused by the quit or by an end names `answer_turn_refusal`.
- A place in the queue is given back however the turn ends.

## artifact contract

### Files created

- `tests/test_turn_refusals.py`

### Files modified

- `backend/sessions/routes_turn.py`, whole
- `tests/test_observation_tool.py`, two lines
- `scripts/baselines/names.json`, `scripts/complexity_baseline.json`

### Edits

1. **`tests/test_turn_refusals.py`**, new. It is made and run first, on the code of today:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""What a turn answers to a body it cannot take, text by text, and which refusal comes first."""

from __future__ import annotations

import json
import os
import socket
import struct
import time
from collections.abc import Iterator
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

import pytest
from _serving import call, serving
from signals_gen import Signal

import server

TRACE = Path(os.environ["SUBSTRATE_TRACE_DIR"]) / "server.jsonl"
NO_TEXT = "POST /api/session/<id>/turn requires body {'text': '...'}"
BAD_RANGE = "context.parent_seq_range must be [lo, hi] with two integers"
BAD_KINDS = "context.kinds must be a list of strings"
NO_SKILL = "skill must be a non-empty string or absent"


@pytest.fixture
def turn(app: server.App, tmp_path: Path) -> Iterator[str]:
    with serving(app) as base:
        asked = {"driver": "deterministic", "workspace": str(tmp_path / "workspace")}
        created = call("POST", f"{base}/api/session", asked)[1]
        yield f"{base}/api/session/{created['session_id']}/turn"


@pytest.mark.parametrize(
    ("body", "refusal"),
    [
        ({}, NO_TEXT),
        ({"text": ""}, NO_TEXT),
        ({"context": 5}, NO_TEXT),
        ({"text": "a", "context": 5}, "context must be an object or absent"),
        ({"text": "a", "context": {}}, BAD_RANGE),
        ({"text": "a", "context": {"parent_seq_range": [1]}}, BAD_RANGE),
        ({"text": "a", "context": {"parent_seq_range": [1, "2"]}}, BAD_RANGE),
        ({"text": "a", "context": {"parent_seq_range": [1, 2], "kinds": "x"}}, BAD_KINDS),
        ({"text": "a", "context": {"parent_seq_range": [1, 2], "kinds": [1]}}, BAD_KINDS),
        ({"text": "a", "skill": ""}, NO_SKILL),
        ({"text": "a", "skill": 5}, NO_SKILL),
        ({"text": "a", "context": {}, "skill": ""}, BAD_RANGE),
        (
            {"text": "a", "skill": "two words"},
            "skill name 'two words' must be letters, digits, '-' or '_'",
        ),
        (
            {"text": "/a", "driver_command": True},
            "This driver has no slash commands (deterministic).",
        ),
        ({"text": "a", "skill": "", "driver_command": True}, NO_SKILL),
        ({"text": "a", "attachments": "x"}, "attachments must be a list or absent"),
    ],
)
def test_a_turn_names_what_it_cannot_take(turn: str, body: dict[str, Any], refusal: str) -> None:
    assert call("POST", turn, body) == (400, {"error": refusal})


def test_a_driver_command_begins_with_a_slash(app: server.App, turn: str) -> None:
    session_id = turn.split("/")[-2]
    app.sessions.manifest_edits.set_driver(session_id, "claude")
    asked = {"text": "a", "driver_command": True}
    assert call("POST", turn, asked) == (400, {"error": "a driver command starts with /"})


def _hang_up_in_the_body(turn: str) -> None:
    address = urlparse(turn)
    head = (
        f"POST {address.path} HTTP/1.1\r\nHost: {address.netloc}\r\n"
        "Content-Length: 100\r\nExpect: 100-continue\r\n\r\n"
    )
    with socket.create_connection((str(address.hostname), address.port), timeout=10) as client:
        client.sendall(head.encode())
        assert client.recv(64).startswith(b"HTTP/1.1 100 ")
        client.setsockopt(socket.SOL_SOCKET, socket.SO_LINGER, struct.pack("ii", 1, 0))


def _traced_since(mark: int) -> list[tuple[str, dict[str, Any]]]:
    records = [json.loads(line) for line in TRACE.read_text().splitlines()[mark:]]
    names = (Signal.SERVER_FAULTED, Signal.API_REFUSED)
    return [(row["name"], row["payload"]) for row in records if row["name"] in names]


def test_a_body_that_cannot_be_read_is_a_fault_and_no_refusal(turn: str) -> None:
    mark = len(TRACE.read_text().splitlines())
    _hang_up_in_the_body(turn)
    deadline = time.monotonic() + 10
    while len(_traced_since(mark)) < 2 and time.monotonic() < deadline:
        time.sleep(0.02)
    [(fault, faulted), (answer, answered)] = _traced_since(mark)
    assert (fault, faulted["error_type"]) == (Signal.SERVER_FAULTED, "ConnectionResetError")
    assert (answer, answered["status"]) == (Signal.API_REFUSED, 500)
```

```
uv run --project . python -m pytest tests/test_turn_refusals.py -q -p no:cacheprovider
```

2. **`backend/sessions/routes_turn.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""A turn: the message posted to a session, its refusals, and the MCP calls a session makes."""

from __future__ import annotations

import re
from functools import partial
from pathlib import Path
from typing import Any

from msgspec import Struct
from signals_gen import Signal

from backend.exchange import Exchange
from backend.sessions.lifecycle import SESSION_DELETED, SESSION_ENDED_MID_TURN
from backend.trace import TRACE
from topologies.session.child_session_delegation.delegate_tool import prefix_context_slice
from topologies.session.events import Attachment, UserMessage
from topologies.session.exceptions import StoppingError
from topologies.session.model_drivers.cli_catalog import KNOWN_CLI_ADAPTERS
from topologies.session.session_inputs.attachments import resolve_attachments
from topologies.session.session_management.session_catalog.manifest import (
    SessionManifest,
    SessionStatus,
)
from topologies.session.session_management.sessions import Sessions
from topologies.session.session_records.record_tail import tail_seq
from topologies.session.turn_execution.exceptions import (
    SessionEndedMidTurnError,
    TornRecordOnResumeError,
)

_SKILL_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]{0,63}")


class _AskedTurn(Struct, frozen=True):
    text: str
    context: dict[str, Any] | None
    slash_source: str
    attachments: tuple[Attachment, ...]
    by_reference: int


def _asked_text(body: dict[str, Any]) -> str:
    text = str(body.get("text") or "")
    if not text:
        raise ValueError("POST /api/session/<id>/turn requires body {'text': '...'}")
    return text


def _list_of[Kind](kind: type[Kind], values: object) -> list[Kind] | None:
    if isinstance(values, list) and all(isinstance(value, kind) for value in values):
        return values
    return None


def _asked_context(body: dict[str, Any]) -> dict[str, Any] | None:
    context = body.get("context")
    if context is None:
        return None
    if not isinstance(context, dict):
        raise ValueError("context must be an object or absent")
    sequence_range = _list_of(int, context.get("parent_seq_range"))
    if sequence_range is None or len(sequence_range) != 2:
        raise ValueError("context.parent_seq_range must be [lo, hi] with two integers")
    kinds = _list_of(str, context.get("kinds", []))
    if kinds is None:
        raise ValueError("context.kinds must be a list of strings")
    return {"parent_seq_range": tuple(sequence_range), "kinds": tuple(kinds)}


def _skill_source(skill: object) -> str:
    if not isinstance(skill, str) or not skill:
        raise ValueError("skill must be a non-empty string or absent")
    if not _SKILL_NAME.fullmatch(skill):
        raise ValueError(f"skill name {skill!r} must be letters, digits, '-' or '_'")
    return f"skill:{skill}"


def _check_driver_command(driver_name: str, text: str) -> None:
    driver = KNOWN_CLI_ADAPTERS.get(driver_name)
    if driver is None or not driver.slash_commands:
        raise ValueError(f"This driver has no slash commands ({driver_name}).")
    if not text.startswith("/"):
        raise ValueError("a driver command starts with /")


def _asked_source(body: dict[str, Any], driver_name: str, text: str) -> str:
    source = "daemon" if body.get("skill") is None else _skill_source(body["skill"])
    if not body.get("driver_command"):
        return source
    _check_driver_command(driver_name, text)
    return "driver"


def _asked_attachments(
    body: dict[str, Any], manifest: SessionManifest
) -> tuple[tuple[Attachment, ...], int]:
    workspace, record_root = Path(manifest.workspace), Path(manifest.record_root)
    try:
        return resolve_attachments(body.get("attachments"), workspace, record_root)
    except OSError as exc:
        raise ValueError(str(exc)) from exc


def _asked_turn(body: dict[str, Any], manifest: SessionManifest) -> _AskedTurn:
    text = _asked_text(body)
    context = _asked_context(body)
    slash_source = _asked_source(body, manifest.driver, text)
    attachments, by_reference = _asked_attachments(body, manifest)
    return _AskedTurn(text, context, slash_source, attachments, by_reference)


def _assembled_prompt(asked: _AskedTurn, record_root: Path) -> str:
    if asked.context is None or not record_root.exists():
        return ""
    sliced = prefix_context_slice(record_root, asked.text, asked.context)
    return sliced if sliced != asked.text else ""


def _turn_message(
    sessions: Sessions,
    session_id: str,
    asked: _AskedTurn,
    _manifest: SessionManifest,
    record_root: Path,
) -> UserMessage:
    turn_index = sessions.turn_queue.next_turn_index(session_id)
    TRACE.emit(
        Signal.TURN_ACCEPTED,
        {
            "session_id": session_id,
            "turn_index": turn_index,
            "attachments": len(asked.attachments),
            "by_reference": asked.by_reference,
        },
    )
    return UserMessage(
        text=asked.text,
        turn_index=turn_index,
        assembled_prompt=_assembled_prompt(asked, record_root),
        slash_source=asked.slash_source,
        attachments=asked.attachments,
    )


def answer_turn_refusal(
    exchange: Exchange, refusal: StoppingError | SessionEndedMidTurnError
) -> None:
    if isinstance(refusal, StoppingError):
        exchange.error(503, str(refusal))
        return
    exchange.json(
        {"ok": False, "status": SessionStatus.ENDED, "error": SESSION_ENDED_MID_TURN}, 410
    )


def _queue_full(sessions: Sessions, position: int) -> dict[str, object]:
    return {
        "ok": False,
        "error": "session queue full",
        "queue_position": position,
        "queue_cap": sessions.turn_queue.turn_queue_cap(),
    }


def session_turn(exchange: Exchange, session_id: str) -> None:
    sessions = exchange.app.sessions
    manifest = sessions.catalog.get(session_id)
    if manifest is None and sessions.catalog.has_session_dir(session_id):
        exchange.json({"ok": False, "status": SessionStatus.ENDED, "error": SESSION_DELETED}, 410)
        return
    if manifest is None:
        exchange.error(404, f"unknown session_id {session_id!r}")
        return
    try:
        asked = _asked_turn(exchange.read_json_body(), manifest)
    except ValueError as exc:
        exchange.error(400, str(exc))
        return
    admitted, position = sessions.turn_queue.try_enqueue_turn(session_id)
    if not admitted:
        exchange.json(_queue_full(sessions, position), 429)
        return
    seq_at_start = tail_seq(Path(manifest.record_root))
    try:
        try:
            updated, record_root = sessions.dispatcher.turn_sync(
                session_id, resume_event_builder=partial(_turn_message, sessions, session_id, asked)
            )
        except (StoppingError, SessionEndedMidTurnError) as refusal:
            answer_turn_refusal(exchange, refusal)
            return
        except TornRecordOnResumeError as exc:
            exchange.record_torn(str(exc))
            return
        except Exception as exc:  # noqa: BLE001 — any other fault of a turn is a 500 that names its type
            exchange.fault(exc)
            return
        exchange.json(
            {
                "seq": seq_at_start,
                "status": updated.status,
                "final_seq": tail_seq(record_root),
                "record": str(record_root),
            }
        )
    finally:
        sessions.turn_queue.dequeue_turn(session_id)


def session_mcp(exchange: Exchange, session_id: str) -> None:
    sessions = exchange.app.sessions
    if sessions.catalog.get(session_id) is None:
        exchange.error(404, f"unknown session_id {session_id!r}")
        return
    try:
        message = exchange.read_json_body()
    except ValueError as exc:
        exchange.error(400, str(exc))
        return
    reply = sessions.channels.handle_jsonrpc(session_id, message)
    if reply is None:
        exchange.send(202, b"", "application/json")
        return
    exchange.json(reply)
```

3. **`tests/test_observation_tool.py`**, in `PLANTED`. Old:

```python
        '"by_reference": by_reference',
        '"by_reference": by_reference + 1',
```

New:

```python
        '"by_reference": asked.by_reference',
        '"by_reference": asked.by_reference + 1',
```

4. The baselines:

```
perl -ni -e 'print unless m{"substrate-ui/backend/sessions/routes_turn\.py"}' scripts/baselines/names.json
uv run --project . python scripts/check_complexity.py --prune
```

### Content assertions

- `sh -c '! grep -nE "\bcast\b|^ +from |-> Any" backend/sessions/routes_turn.py'`
- `sh -c '! grep -n "routes_turn.py" scripts/complexity_baseline.json scripts/baselines/names.json'`

### Command exit codes

- `uv run --project . ruff check backend/sessions tests/test_turn_refusals.py tests/test_observation_tool.py` returns 0
- `uv run --project . ruff format --check backend/sessions tests/test_turn_refusals.py tests/test_observation_tool.py` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115 backend/sessions/routes_turn.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check backend/sessions/routes_turn.py tests/test_turn_refusals.py` returns 0
- `uv run --project . mypy server.py backend topologies command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_complexity.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python scripts/check_server_refs.py` returns 0
- `uv run --project . python -m pytest tests/test_turn_refusals.py tests/test_server_session_turn.py tests/test_server_session_turn_context.py tests/test_server_session_queue_cap.py tests/test_server_signals.py tests/test_driver_slash_pass_through_123.py tests/test_turn_attachments_388.py tests/test_turn_attachments_446.py tests/test_turn_attachments_453.py tests/test_server_session_interrupt.py tests/test_observation_tool.py tests/test_handler_dispatch.py tests/orchestration/test_modules_import_alone.py -q -p no:cacheprovider` returns 0

## observation contract

`test_observation_tool.py` plays a session against the server as a process, and finds the change it plants in the payload of `TURN_ACCEPTED`. The tests of the route post turns over a served backend.

## rules

- 11 and 14: each field that can be refused has its function, and the route reads a value that is right.
- 16: a turn asked for is a Struct; two values typed `Any` and two casts go.
- 9: two imports inside functions stand at the top.
- 20: the place in the queue is given back in `finally`.

## done criteria

`session_turn` is under the limit of 10 and holds no check of a field.

## notes

The driver of a session is read from the manifest the route has read already. It was read a second time from the catalog, a few lines later in the same request.

The route answered 503 for an app without sessions. Card 618 makes the sessions with the app, so the branch goes.

An `OSError` is a refusal around the attachments alone. `_asked_attachments` turns it into one, so the route catches `ValueError` and an error of the socket goes on to the handler.

The test of that fault asks for `100 Continue`. The server sends it once it has read the head of the request, so the client hangs up in the body and at no other place. The client is gone before the answer, so the test reads the answer's code from the trace.

The answer is written outside the `except` clauses and before the place in the queue is given back, as today, so one `try` stands in another.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One file and its test, with the test that plants a change in it.
