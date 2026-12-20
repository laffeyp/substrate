---
id: 636
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 636 — an event stream asks what is unseen

*Committed in substrate-ui.*

## scope

In `backend/sessions/routes_events.py` the two streams ask small functions for an event's number, whether it ends the run, where a client goes on from, and whether a folder is one the app serves. A new test pins what both streams send, frame by frame.

## prerequisites

- 419 (changes the imports)
- 618 (an app always has its sessions, and `App()` is complete)
- 635 (changes `scripts/baselines/names.json`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `backend/sessions/routes_events.py`, as card 419 leaves it
- `backend/exchange.py`, `begin_stream`
- `../substrate/src/substrate/record/live.py`, `attach`
- `tests/test_server_session_sse.py`, `tests/_serving.py`, `tests/conftest.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Both streams send the frames of today, byte for byte. A session's stream numbers each frame; a record's does not.
- A record's stream gives the end of the run whatever the client has seen, and closes after it. A session's stream closes after an end that the client has not seen.
- A record is served only from the runs folder or the sessions folder, after every link in its path is resolved.

## artifact contract

### Files created

- `tests/test_event_stream_routes.py`

### Files modified

- `backend/sessions/routes_events.py`, whole
- `scripts/baselines/names.json`, `scripts/complexity_baseline.json`

### Edits

1. **`tests/test_event_stream_routes.py`**, new. It is made and run first, on the code of today:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""What the two event streams send: every event past the asked one, each in its frame, and the end
of a record whose run has finished."""

from __future__ import annotations

import json
from collections.abc import Iterator
from pathlib import Path
from typing import Any
from urllib.parse import quote
from urllib.request import Request, urlopen

import pytest
from _serving import call, serving

import server
from substrate import RUN_FINALISED, read_record

FAR = 10_000


@pytest.fixture
def base() -> Iterator[str]:
    with serving(server.App()) as url:
        yield url


@pytest.fixture
def ended(base: str, tmp_path: Path) -> tuple[str, Path]:
    asked = {"driver": "deterministic", "workspace": str(tmp_path / "workspace")}
    status, created = call("POST", f"{base}/api/session", asked)
    assert status == 200, created
    session = f"{base}/api/session/{created['session_id']}"
    assert call("POST", f"{session}/turn", {"text": "hello"})[0] == 200
    assert call("POST", f"{session}/end", {"source": "user_end"})[0] == 200
    return session, Path(created["record"])


def _streamed(url: str, headers: dict[str, str] | None = None) -> str:
    with urlopen(Request(url, headers=headers or {}), timeout=10) as answer:
        assert answer.headers["Content-Type"] == "text/event-stream"
        return answer.read().decode()


def _by_path(base: str, record: Path, since_seq: int) -> str:
    return f"{base}/api/records/by-path/events?path={quote(str(record))}&since_seq={since_seq}"


def _envelopes(streamed: str) -> list[dict[str, Any]]:
    frames = streamed.removesuffix("\n\n").split("\n\n")
    return [json.loads(frame.removeprefix("data: ")) for frame in frames]


def test_a_records_stream_holds_every_event_and_closes_at_its_end(
    base: str, ended: tuple[str, Path]
) -> None:
    _session, record = ended
    written = list(read_record(record, resolve_blobs=True))
    assert _envelopes(_streamed(_by_path(base, record, -1))) == written
    assert _envelopes(_streamed(_by_path(base, record, 3))) == written[4:]


def test_a_records_stream_gives_its_end_whatever_was_seen(
    base: str, ended: tuple[str, Path]
) -> None:
    _session, record = ended
    [last] = _envelopes(_streamed(_by_path(base, record, FAR)))
    assert last["kind"] == RUN_FINALISED


def test_a_records_stream_refuses_a_folder_that_holds_no_record_of_the_app(
    base: str, tmp_path: Path
) -> None:
    asked = f"{base}/api/records/by-path/events?path="
    absent = str(tmp_path / "absent")
    assert call("GET", asked + quote(absent)) == (
        404,
        {"error": f"no record directory at {absent!r}"},
    )
    assert call("GET", asked + quote(str(tmp_path))) == (
        403,
        {"error": f"path {str(tmp_path)!r} outside allowed record roots"},
    )


def test_a_sessions_stream_numbers_each_frame_and_says_its_end(ended: tuple[str, Path]) -> None:
    session, record = ended
    written = list(read_record(record, resolve_blobs=True))
    *frames, end, rest = _streamed(f"{session}/events").split("\n\n")
    assert [frame.split("\n")[0] for frame in frames] == [f"id: {row['seq']}" for row in written]
    assert [json.loads(frame.split("\ndata: ")[1]) for frame in frames] == written
    assert (end, rest) == ("event: end\ndata: end", "")


@pytest.mark.parametrize(
    ("since_seq", "last_event_id", "first"), [(1, "4", 5), (4, "1", 5), (4, "x", 5)]
)
def test_a_sessions_stream_goes_on_from_the_later_of_the_two_places(
    ended: tuple[str, Path], since_seq: int, last_event_id: str, first: int
) -> None:
    session, _record = ended
    streamed = _streamed(
        f"{session}/events?since_seq={since_seq}", {"Last-Event-ID": last_event_id}
    )
    assert streamed.startswith(f"id: {first}\n")
```

```
uv run --project . python -m pytest tests/test_event_stream_routes.py -q -p no:cacheprovider
```

2. **`backend/sessions/routes_events.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""A session's event stream, and a record's stream by its folder."""

from __future__ import annotations

import contextlib
import time
from pathlib import Path
from typing import Any

import msgspec
from substrate import RUN_FINALISED, attach, substrate_home

from backend.exchange import Exchange
from topologies.session.session_management import state_folders

_RECORD_POLL_S = 0.1
_SESSION_POLL_S = 0.2
_PING_S = 15.0


def _sequence(envelope: dict[str, Any]) -> int:
    return int(envelope.get("seq", -1))


def _is_end(envelope: dict[str, Any]) -> bool:
    return envelope.get("kind") == RUN_FINALISED


def _is_served(folder: Path) -> bool:
    roots = (state_folders.runs_dir(), substrate_home() / "sessions")
    return any(folder.is_relative_to(root.resolve()) for root in roots)


def _send_frame(exchange: Exchange, frame: bytes) -> None:
    exchange.wfile.write(frame)
    exchange.wfile.flush()


def record_events_by_path(exchange: Exchange, raw_path: str, since_seq: int) -> None:
    try:
        folder = Path(raw_path).resolve()
    except (OSError, RuntimeError) as exc:
        exchange.error(400, f"path could not be resolved: {exc}")
        return
    if not folder.is_dir():
        exchange.error(404, f"no record directory at {raw_path!r}")
        return
    if not _is_served(folder):
        exchange.error(403, f"path {raw_path!r} outside allowed record roots")
        return
    exchange.begin_stream()
    with contextlib.suppress(OSError):
        follower = attach(folder, resolve_blobs=True)
        finished = False
        while not finished:
            for envelope in follower.read_new():
                if _is_end(envelope) or _sequence(envelope) > since_seq:
                    _send_frame(exchange, b"data: " + msgspec.json.encode(envelope) + b"\n\n")
                finished = finished or _is_end(envelope)
            if not finished:
                time.sleep(_RECORD_POLL_S)


def _place_to_go_on_from(exchange: Exchange, since_seq: int) -> int:
    try:
        return max(since_seq, int(exchange.headers.get("Last-Event-ID", since_seq)))
    except ValueError:
        return since_seq


def _session_frame(envelope: dict[str, Any]) -> bytes:
    number = str(_sequence(envelope)).encode()
    return b"id: " + number + b"\ndata: " + msgspec.json.encode(envelope) + b"\n\n"


def session_events(exchange: Exchange, session_id: str, since_seq: int) -> None:
    manifest = exchange.app.sessions.catalog.get(session_id)
    if manifest is None:
        exchange.error(404, f"unknown session_id {session_id!r}")
        return
    seen = _place_to_go_on_from(exchange, since_seq)
    exchange.begin_stream()
    with contextlib.suppress(OSError):
        follower = attach(Path(manifest.record_root), resolve_blobs=True)
        last_write = time.monotonic()
        while True:
            unseen = [envelope for envelope in follower.read_new() if _sequence(envelope) > seen]
            for envelope in unseen:
                _send_frame(exchange, _session_frame(envelope))
                last_write = time.monotonic()
            if unseen and _is_end(unseen[-1]):
                _send_frame(exchange, b"event: end\ndata: end\n\n")
                return
            if time.monotonic() - last_write >= _PING_S:
                _send_frame(exchange, b": ping\n\n")
                last_write = time.monotonic()
            time.sleep(_SESSION_POLL_S)
```

3. The baselines:

```
perl -ni -e 'print unless m{"substrate-ui/backend/sessions/routes_events\.py"}' scripts/baselines/names.json
uv run --project . python scripts/check_complexity.py --prune
```

### Content assertions

- `sh -c '! grep -nE "^ +from |_Path" backend/sessions/routes_events.py'`
- `sh -c '! grep -n "routes_events.py" scripts/complexity_baseline.json scripts/baselines/names.json'`

### Command exit codes

- `uv run --project . ruff check backend/sessions tests/test_event_stream_routes.py` returns 0
- `uv run --project . ruff format --check backend/sessions tests/test_event_stream_routes.py` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115 backend/sessions/routes_events.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check backend/sessions/routes_events.py tests/test_event_stream_routes.py` returns 0
- `uv run --project . mypy server.py backend topologies command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_complexity.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python scripts/check_server_refs.py` returns 0
- `uv run --project . python -m pytest tests/test_event_stream_routes.py tests/test_server_session_sse.py tests/test_server_security_boundary_110.py tests/test_handler_dispatch.py tests/orchestration/test_modules_import_alone.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. The new test reads both streams to their end over a served backend, and `test_server_session_sse.py` reads one while a turn runs.

## rules

- 11 and 14: whether a folder is served, where a client goes on from and whether an event ends the run are a function each.
- 12: `Path.is_relative_to` in place of a loop that catches `ValueError`.
- 21: the new test reads the streams through the routes.

## done criteria

Both streams are under the limit of 10, and a test holds each of their frames.

## notes

No test read a record's stream by its folder; `test_server_security_boundary_110.py` reads one of its refusals. So the new test comes first, on the old code. It makes an app of its own, because a record is served by its folder only from under the state root, and the app of the fixture keeps its sessions elsewhere.

The stream of a session answered 503 for an app without sessions. Card 618 makes the sessions with the app, so the branch goes.

`is_dir` is false for a path that does not exist, so one question does for two. `BrokenPipeError` and `ConnectionResetError` are each an `OSError`.

The events of a record are read in the order of their numbers, so the last unseen one is the last one read.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file and its test, with the baselines.
