---
id: 645
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 645 — the frame of a stream has one writer

*Committed in substrate-ui.*

## scope

`Exchange.send_frame` in `backend/exchange.py` writes one frame of an event stream. The four streams, in the driver routes, the read routes and the event routes, call it, and no route writes to the socket itself. A new test pins the bytes of each stream.

## prerequisites

- 609 (the last card that changes `exchange.py`)
- 626, 631, 636 (write the three route modules)
- 618 (`App()` is complete)
- 644

## context_files

- `../standards/python-form.md`, rule 12
- `../sdd-kit-3/AGENTS.md`
- `backend/exchange.py`, as card 609 leaves it
- `backend/drivers/routes.py`, `backend/workspace/routes_read.py`, `backend/sessions/routes_events.py`, as cards 626, 631 and 636 leave them
- `tests/test_pty_routes_characterization.py`, `tests/test_event_stream_routes.py`, `tests/test_workspace_watch_349.py`

## signal contract

### Emits

- none — behavior-preserving. `FILES_WATCH_OPENED` and `FILES_WATCH_CLOSED` are written when they are today.

### Consumes

- the files under `context_files`

### Invariants

- Each stream sends the bytes of today: one write and one flush to a frame.
- `send_frame` catches nothing. When the reader has gone, the write raises an `OSError`, and each route ends its stream as it does today.
- The streams differ as they do today:

| Stream | Frames | Ping | Asks if the reader is there | When the reader has gone |
| --- | --- | --- | --- | --- |
| a sign-in | `data`, then `event: exit` with its data | none | no | ends in silence |
| a record by its folder | `data` | none | no | ends in silence |
| a session | `id` and `data`, then `event: end` with its data | after 15 seconds | no | ends in silence |
| a watch | `event: ready` with its data, then `data` | after 15 seconds | twice a second | writes `FILES_WATCH_CLOSED` |

## artifact contract

### Files created

- `tests/test_stream_frames.py`

### Files modified

- `backend/exchange.py`, one method
- `backend/drivers/routes.py`, `backend/workspace/routes_read.py`, `backend/sessions/routes_events.py`
- `WORKING_AGREEMENT.md`, one row

### Edits

1. **`tests/test_stream_frames.py`**, new. It is made and run first, on the code as card 644 leaves it:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The bytes each event stream puts on the wire, frame by frame."""

from __future__ import annotations

import base64
import http.client
import os
import sys
from collections.abc import Iterator
from contextlib import closing
from pathlib import Path
from urllib.parse import quote, urlparse

import msgspec
import pytest
from _serving import call, serving

import server
from backend.sessions import routes_events
from backend.workspace import routes_read
from substrate import read_record
from topologies.session.model_drivers import cli_catalog
from topologies.session.model_drivers.driver import Driver

PING = b": ping\n\n"


@pytest.fixture
def base() -> Iterator[str]:
    with serving(server.App()) as url:
        yield url


@pytest.fixture
def session(base: str, tmp_path: Path) -> tuple[str, Path]:
    workspace = tmp_path / "workspace"
    workspace.mkdir()
    (workspace / "a.txt").write_text("a\n")
    asked = {"driver": "deterministic", "workspace": str(workspace)}
    status, created = call("POST", f"{base}/api/session", asked)
    assert status == 200, created
    path = f"/api/session/{created['session_id']}"
    assert call("POST", f"{base}{path}/turn", {"text": "hello"})[0] == 200
    return path, Path(created["record"])


def _connection(base: str) -> http.client.HTTPConnection:
    address = urlparse(base)
    return http.client.HTTPConnection(str(address.hostname), address.port, timeout=15)


def _whole(base: str, path: str) -> bytes:
    with closing(_connection(base)) as connection:
        connection.request("GET", path)
        return connection.getresponse().read()


def test_a_sign_in_sends_its_output_and_its_exit(
    base: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    command = (sys.executable, "-c", "print('failed'); raise SystemExit(3)")
    driver = Driver(name="failing", login_command=command)
    monkeypatch.setitem(cli_catalog.KNOWN_CLI_ADAPTERS, "failing", driver)
    sign_in_id = call("POST", f"{base}/api/cli/failing/pty/start")[1]["sid"]
    stream = f"/api/cli/failing/pty/stream/{sign_in_id}"
    _whole(base, stream)
    output = base64.b64encode(b"failed\r\n")
    assert _whole(base, stream) == (
        b"data: " + output + b'\n\nevent: exit\ndata: {"exit_code":3}\n\n'
    )


def test_a_record_sends_each_event_and_a_session_its_number_too(
    base: str, session: tuple[str, Path]
) -> None:
    path, record = session
    assert call("POST", f"{base}{path}/end", {"source": "user_end"})[0] == 200
    rows = [
        (row["seq"], msgspec.json.encode(row)) for row in read_record(record, resolve_blobs=True)
    ]
    by_path = f"/api/records/by-path/events?path={quote(str(record))}"
    assert _whole(base, by_path) == b"".join(b"data: " + row + b"\n\n" for _, row in rows)
    numbered = [b"id: %d\ndata: " % number + row + b"\n\n" for number, row in rows]
    assert _whole(base, f"{path}/events") == b"".join(numbered) + b"event: end\ndata: end\n\n"


def test_a_session_with_nothing_new_sends_a_ping(
    base: str, session: tuple[str, Path], monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(routes_events, "_PING_S", 0.0)
    with closing(_connection(base)) as connection:
        connection.request("GET", f"{session[0]}/events?since_seq=10000")
        assert connection.getresponse().read(2 * len(PING)) == 2 * PING


def test_a_watch_sends_that_it_is_ready_then_a_change_then_a_ping(
    base: str, session: tuple[str, Path], tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    ready = b'event: ready\ndata: {"files":1,"truncated":false}\n\n'
    change = b'data: {"changes":[{"path":"b.txt","change":"created"}]}\n\n'
    (tmp_path / "b.txt").write_text("b\n")
    with closing(_connection(base)) as connection:
        connection.request("GET", f"{session[0]}/files/watch")
        answer = connection.getresponse()
        assert answer.read(len(ready)) == ready
        os.replace(tmp_path / "b.txt", tmp_path / "workspace" / "b.txt")
        assert answer.read(len(change)) == change
        monkeypatch.setattr(routes_read, "_WATCH_PING_S", 0.0)
        assert answer.read(len(PING)) == PING
```

```
uv run --project . python -m pytest tests/test_stream_frames.py -q -p no:cacheprovider
```

2. **`backend/exchange.py`**, below `begin_stream`. Old:

```python
        self.end_headers()

    def send(self, code: int, body: bytes, ctype: str) -> None:
```

New:

```python
        self.end_headers()

    def send_frame(self, *lines: bytes) -> None:
        self.wfile.write(b"\n".join(lines) + b"\n\n")
        self.wfile.flush()

    def send(self, code: int, body: bytes, ctype: str) -> None:
```

3. **`backend/drivers/routes.py`**, in `cli_pty_stream_endpoint`. Old:

```python
                exchange.wfile.write(b"data: " + base64.b64encode(output.data) + b"\n\n")
                exchange.wfile.flush()
```

New:

```python
                exchange.send_frame(b"data: " + base64.b64encode(output.data))
```

Old:

```python
                exchange.wfile.write(b"event: exit\ndata: " + ending + b"\n\n")
                exchange.wfile.flush()
```

New:

```python
                exchange.send_frame(b"event: exit", b"data: " + ending)
```

4. **`backend/workspace/routes_read.py`**. The function goes, with the two blank lines below it:

```python
def _send_frame(exchange: Exchange, frame: bytes) -> None:
    exchange.wfile.write(frame)
    exchange.wfile.flush()
```

In `session_files_watch`. Old:

```python
        _send_frame(exchange, b"event: ready\ndata: " + msgspec.json.encode(opened) + b"\n\n")
```

New:

```python
        exchange.send_frame(b"event: ready", b"data: " + msgspec.json.encode(opened))
```

Old:

```python
                body = msgspec.json.encode({"changes": changes})
                _send_frame(exchange, b"data: " + body + b"\n\n")
```

New:

```python
                exchange.send_frame(b"data: " + msgspec.json.encode({"changes": changes}))
```

Old:

```python
                _send_frame(exchange, b": ping\n\n")
```

New:

```python
                exchange.send_frame(b": ping")
```

5. **`backend/sessions/routes_events.py`**. The function goes, with the two blank lines below it:

```python
def _send_frame(exchange: Exchange, frame: bytes) -> None:
    exchange.wfile.write(frame)
    exchange.wfile.flush()
```

So does this one:

```python
def _session_frame(envelope: dict[str, Any]) -> bytes:
    number = str(_sequence(envelope)).encode()
    return b"id: " + number + b"\ndata: " + msgspec.json.encode(envelope) + b"\n\n"
```

In `record_events_by_path`. Old:

```python
                    _send_frame(exchange, b"data: " + msgspec.json.encode(envelope) + b"\n\n")
```

New:

```python
                    exchange.send_frame(b"data: " + msgspec.json.encode(envelope))
```

In `session_events`. Old:

```python
                _send_frame(exchange, _session_frame(envelope))
```

New:

```python
                number, event = b"%d" % _sequence(envelope), msgspec.json.encode(envelope)
                exchange.send_frame(b"id: " + number, b"data: " + event)
```

Old:

```python
                _send_frame(exchange, b"event: end\ndata: end\n\n")
```

New:

```python
                exchange.send_frame(b"event: end", b"data: end")
```

Old:

```python
                _send_frame(exchange, b": ping\n\n")
```

New:

```python
                exchange.send_frame(b": ping")
```

6. **`WORKING_AGREEMENT.md`**, the row of `backend/exchange.py`. Old:

```
`fault`, `begin_stream`, `read_json_body`,
```

New:

```
`fault`, `begin_stream`, `send_frame` (the one writer of an event stream's frame), `read_json_body`,
```

### Content assertions

- Only the exchange writes to the socket: `test "$(git grep -l 'wfile' -- backend)" = "backend/exchange.py"`
- `sh -c '! git grep -nE "_send_frame|_session_frame" -- backend'`

### Command exit codes

- `uv run --project . ruff check backend tests/test_stream_frames.py` returns 0
- `uv run --project . ruff format --check backend tests/test_stream_frames.py` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115 backend/drivers/routes.py backend/workspace/routes_read.py backend/sessions/routes_events.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check backend/exchange.py backend/drivers/routes.py backend/workspace/routes_read.py backend/sessions/routes_events.py tests/test_stream_frames.py` returns 0
- `uv run --project . mypy server.py backend topologies command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_complexity.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python scripts/check_server_refs.py` returns 0
- `uv run --project . python -m pytest tests/test_stream_frames.py tests/test_event_stream_routes.py tests/test_server_session_sse.py tests/test_pty_routes_characterization.py tests/test_workspace_watch_349.py tests/test_daemon_descriptor_bound.py tests/test_handler_dispatch.py tests/orchestration/test_modules_import_alone.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. The new test reads each stream from a served backend and compares the bytes. `test_daemon_descriptor_bound.py` hangs up on a watch and waits for `FILES_WATCH_CLOSED`.

## rules

- 12: a frame is written in one place, beside the method that opens its stream.
- 14: the method writes a frame. What a frame holds and when it is sent stay with the route.
- 21: the new test reads the wire, not the method.

## done criteria

A route gives the lines of a frame, and knows neither how a frame ends nor the socket.

## notes

More than two files change because the method and its callers change together: a caller left behind would be a second writer.

The test sets the two waits before a ping to nothing, where it would wait 15 seconds for each.

The watch's test puts its file in place with a rename, so that no look at the folder finds it half written.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One method and its callers, one concept.
