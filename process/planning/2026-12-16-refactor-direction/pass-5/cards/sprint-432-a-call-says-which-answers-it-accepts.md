---
id: 432
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 432 — a call says which answers it accepts

*Committed in substrate-ui.*

## scope

In `command_line/daemon_client.py` one function sends a request and raises `DaemonError` for a status its caller does not accept, where eight functions each did so. The imports stand at the top, and a connection that fails is passed over in one place.

## prerequisites

- 405, 421 (change the file)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `command_line/daemon_client.py`, as card 421 leaves it
- `command_line/exceptions.py`
- `tests/orchestration/command_line/test_chat_last_reply.py`, `test_session_verbs.py`, `test_chat_signals.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Each function keeps its name, its parameters, its route, its body and the statuses it accepts: 200, but for `end_session` (200, 410), `patch_session` (200, 409), `delete_session` (204, 404) and `by_name` (200, 404).
- The socket is tried before TCP, and the port of TCP is read only when the socket did not answer.
- The text of `DaemonNotRunningError` does not change.

## artifact contract

### Files created

- none

### Files modified

- `command_line/daemon_client.py`

### Edits

**`command_line/daemon_client.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The command line's HTTP client of the daemon: `daemon.sock` first, then TCP `127.0.0.1:8765`
(`SUBSTRATE_DAEMON_HOST` and `SUBSTRATE_DAEMON_PORT` override the TCP pair)."""

from __future__ import annotations

import contextlib
import http.client
import json
import os
import socket
from collections.abc import Iterator
from pathlib import Path
from typing import Any
from urllib.parse import quote

from command_line.exceptions import DaemonError, DaemonNotRunningError
from substrate import substrate_home


class _UnixHTTPConnection(http.client.HTTPConnection):
    def __init__(self, socket_path: str, timeout: float | None = None) -> None:
        super().__init__("localhost", timeout=timeout)
        self._socket_path = socket_path

    def connect(self) -> None:
        unix_socket = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        if self.timeout is not None:
            unix_socket.settimeout(self.timeout)
        unix_socket.connect(self._socket_path)
        self.sock = unix_socket


def _socket_path() -> Path:
    return Path(os.environ.get("SUBSTRATE_DAEMON_SOCK", str(substrate_home() / "daemon.sock")))


def tcp_host_port() -> tuple[str, int]:
    return (
        os.environ.get("SUBSTRATE_DAEMON_HOST", "127.0.0.1"),
        int(os.environ.get("SUBSTRATE_DAEMON_PORT", "8765")),
    )


def _connections(timeout: float | None) -> Iterator[http.client.HTTPConnection]:
    socket_path = _socket_path()
    if socket_path.exists():
        yield _UnixHTTPConnection(str(socket_path), timeout=timeout)
    host, port = tcp_host_port()
    yield http.client.HTTPConnection(host, port, timeout=timeout)


def connect(timeout: float | None = 5.0) -> http.client.HTTPConnection:
    for connection in _connections(timeout):
        with contextlib.suppress(OSError):
            connection.connect()
            return connection
    host, port = tcp_host_port()
    raise DaemonNotRunningError(
        f"neither UDS ({_socket_path()}) nor TCP ({host}:{port}) accepted a connection"
    )


def is_running(timeout: float = 1.0) -> bool:
    try:
        connect(timeout=timeout).close()
    except DaemonNotRunningError:
        return False
    return True


def _decoded(raw: bytes) -> dict[str, Any]:
    try:
        return json.loads(raw) if raw else {}
    except json.JSONDecodeError:
        return {"raw": raw.decode(errors="replace")}


def _call(
    method: str,
    path: str,
    body: dict[str, Any] | None = None,
    *,
    accepted: tuple[int, ...] = (200,),
    timeout: float | None = 30.0,
) -> tuple[int, dict[str, Any]]:
    data = json.dumps(body).encode() if body is not None else b""
    headers = {"Content-Type": "application/json"} if body is not None else {}
    with contextlib.closing(connect(timeout=timeout)) as connection:
        connection.request(method, path, body=data, headers=headers)
        response = connection.getresponse()
        answer = _decoded(response.read())
    if response.status not in accepted:
        raise DaemonError(response.status, answer)
    return response.status, answer


def create_session(
    driver: str,
    *,
    name: str | None = None,
    workspace: str | None = None,
    workspace_shape: str | None = None,
    seed_text: str | None = None,
    bundle: str | None = None,
) -> dict[str, Any]:
    chosen = {
        "name": name,
        "workspace": workspace,
        "workspace_shape": workspace_shape,
        "seed_text": seed_text,
        "bundle": bundle,
    }
    body = {"driver": driver} | {key: value for key, value in chosen.items() if value is not None}
    _, session = _call("POST", "/api/session", body)
    return session


def turn(
    session_id: str,
    text: str,
    *,
    context: dict[str, Any] | None = None,
    timeout: float | None = None,
) -> dict[str, Any]:
    body: dict[str, Any] = {"text": text}
    if context is not None:
        body["context"] = context
    _, outcome = _call("POST", f"/api/session/{session_id}/turn", body, timeout=timeout)
    return outcome


def interrupt(session_id: str, *, max_wait_ms: int = 3000) -> dict[str, Any]:
    _, outcome = _call("POST", f"/api/session/{session_id}/interrupt?max_wait_ms={max_wait_ms}")
    return outcome


def end_session(session_id: str, *, source: str = "user_end") -> dict[str, Any]:
    path = f"/api/session/{session_id}/end"
    _, outcome = _call("POST", path, {"source": source}, accepted=(200, 410))
    return outcome


def patch_session(session_id: str, **fields: str | list[str]) -> dict[str, Any]:
    _, session = _call("PATCH", f"/api/session/{session_id}", dict(fields), accepted=(200, 409))
    return session


def delete_session(session_id: str) -> None:
    _call("DELETE", f"/api/session/{session_id}", accepted=(204, 404))


def list_sessions() -> dict[str, Any]:
    _, buckets = _call("GET", "/api/session")
    return buckets


def by_name(name: str) -> dict[str, Any] | None:
    status, session = _call("GET", f"/api/session/by-name/{quote(name)}", accepted=(200, 404))
    return session if status == 200 else None


__all__ = [
    "by_name",
    "connect",
    "create_session",
    "delete_session",
    "end_session",
    "interrupt",
    "is_running",
    "list_sessions",
    "patch_session",
    "tcp_host_port",
    "turn",
]
```

### Content assertions

- `sh -c 'test "$(grep -c "raise DaemonError" command_line/daemon_client.py)" -eq 1'`
- With no socket and a port nothing listens on, the client says so in the words of today:

```
env SUBSTRATE_DAEMON_SOCK=/nonexistent/socket SUBSTRATE_DAEMON_PORT=1 uv run --project . python -c '
from command_line import daemon_client
from command_line.exceptions import DaemonNotRunningError
assert daemon_client.is_running(timeout=0.5) is False
try:
    daemon_client.list_sessions()
except DaemonNotRunningError as error:
    assert str(error) == "neither UDS (/nonexistent/socket) nor TCP (127.0.0.1:1) accepted a connection", error
else:
    raise AssertionError("a daemon answered")
'
```

### Command exit codes

- `uv run --project . ruff check command_line` returns 0
- `uv run --project . ruff format --check command_line` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select N818,D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115 command_line/daemon_client.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check command_line/daemon_client.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_complexity.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/command_line tests/test_server_composition_111.py tests/orchestration/test_modules_import_alone.py -q -p no:cacheprovider` returns 0

## observation contract

`test_session_verbs.py`, `test_chat_signals.py` and `test_chat_last_reply.py` call each route but `bundle`'s on a served daemon, and read the state the daemon then holds.

## rules

- 11, 12: what counts as a refusal is decided in one place, and each call names only what it accepts.
- 14: `connect` goes through the two ways to reach the daemon in order; neither way is nested in the other.
- 16: what a `PATCH` takes is text or a list of texts, which are the fields the verbs send.
- 19: only the failure to connect is passed over, and only until the last way has been tried. `ConnectionRefusedError` is an `OSError`, so one name is enough.

## done criteria

`daemon_client.py` raises `DaemonError` in one line.

## notes

`patch_session` put the status into the answer under `_status`. No code reads that key: `git grep '_status"\]'` finds the one line that wrote it. It goes.

The answers stay the daemon's JSON. The verbs print two or three fields of them, and the window holds their types.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One file, one concept.
