---
id: 437
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 437 — the terminal draws each kind of event

*Committed in substrate-ui.*

## scope

In `command_line/chat_stream.py` a table gives each kind of event the function that draws it, and reading the stream is cut from drawing it. The errors of a connection are caught by name. `test_chat_loop.py` reads what the terminal shows through pytest.

## prerequisites

- 412 (changes both the module and the names it compares)
- 421 (gives `DaemonNotRunningError` its home)
- 432 (rewrites `daemon_client.connect`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `command_line/chat_stream.py`, as card 412 leaves it
- `command_line/daemon_client.py`, as card 432 leaves it
- `tests/orchestration/command_line/test_chat_loop.py`
- `daemon/exchange.py`, `begin_stream`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- A reply goes to standard output. Tool calls, results and, when asked for, the lifecycle go to standard error, in the words of today. A `FinalAnswer` draws nothing.
- The stream is read from its first event until `RunFinalised`, the end of the connection, or `stop_event`.
- A dropped connection ends the stream without a word, as today.

## artifact contract

### Files created

- none

### Files modified

- `command_line/chat_stream.py`
- `tests/orchestration/command_line/test_chat_loop.py`
- `scripts/complexity_baseline.json` and `scripts/baselines/names.json`, the entries of the two files

### Edits

1. **`command_line/chat_stream.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""A session's event stream on a terminal: how a record line is drawn and how the stream is read."""

from __future__ import annotations

import contextlib
import http.client
import json
import threading
from collections.abc import Callable, Iterable, Iterator
from typing import Any

import click

from command_line import daemon_client
from command_line.console import console
from command_line.exceptions import DaemonNotRunningError
from substrate import RUN_FINALISED
from topologies.session.events import ModelReply, ToolCall, ToolResult

READ_BYTES = 65536
DATA_FIELD = b"data: "


def _draw_reply(payload: dict[str, Any]) -> None:
    text = str(payload.get("text", ""))
    if text:
        click.echo(text)


def _draw_tool_call(payload: dict[str, Any]) -> None:
    given = payload.get("args", [])
    shown = ", ".join(repr(value) for value in given) if isinstance(given, list) else str(given)
    console.print(f"→ {payload.get('tool', '?')}({shown})")


def _draw_tool_result(payload: dict[str, Any]) -> None:
    if payload.get("ok", True):
        console.print(f"← ok ({len(json.dumps(payload.get('output', '')))} bytes)")
    else:
        console.print(f"← FAIL: {payload.get('error', 'unknown')}")


_DRAW: dict[str, Callable[[dict[str, Any]], None]] = {
    ModelReply.__name__: _draw_reply,
    ToolCall.__name__: _draw_tool_call,
    ToolResult.__name__: _draw_tool_result,
}


def render_stream_line(event: dict[str, Any], *, verbose: bool = False) -> None:
    kind = str(event.get("kind", ""))
    payload = event.get("payload") or {}
    if not isinstance(payload, dict):
        return
    if kind in _DRAW:
        _DRAW[kind](payload)
    elif verbose and kind.startswith("substrate."):
        console.print(f"[substrate] {kind}")


def _event_blocks(
    connection: http.client.HTTPConnection, session_id: str, stop_event: threading.Event
) -> Iterator[bytes]:
    waiting = b""
    try:
        connection.request("GET", f"/api/session/{session_id}/events?since_seq=-1")
        with connection.getresponse() as response:
            while not stop_event.is_set() and (chunk := response.read1(READ_BYTES)):
                *blocks, waiting = (waiting + chunk).split(b"\n\n")
                yield from blocks
    except (OSError, http.client.HTTPException):
        return


def _events(blocks: Iterable[bytes]) -> Iterator[dict[str, Any]]:
    for block in blocks:
        for line in block.splitlines():
            if not line.startswith(DATA_FIELD):
                continue
            try:
                event = json.loads(line.removeprefix(DATA_FIELD))
            except ValueError:
                continue
            yield event


def sse_stream(session_id: str, stop_event: threading.Event, *, verbose: bool = False) -> None:
    try:
        connection = daemon_client.connect(timeout=None)
    except DaemonNotRunningError:
        return
    with contextlib.closing(connection):
        for event in _events(_event_blocks(connection, session_id, stop_event)):
            render_stream_line(event, verbose=verbose)
            if event.get("kind") == RUN_FINALISED:
                stop_event.set()
                return
```

2. **`tests/orchestration/command_line/test_chat_loop.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The chat loop's stream: how a record line is drawn, and a reader thread that follows a running
daemon's events while a turn runs."""

from __future__ import annotations

import threading
import time
from pathlib import Path
from typing import Any

import pytest

from command_line import chat_stream, daemon_client
from served_daemon import served_daemon


def test_a_reply_goes_to_standard_output(capsys: pytest.CaptureFixture[str]) -> None:
    chat_stream.render_stream_line({"kind": "ModelReply", "payload": {"text": "hello"}})

    assert capsys.readouterr() == ("hello\n", "")


@pytest.mark.parametrize(
    ("event", "line"),
    [
        (
            {"kind": "ToolCall", "payload": {"tool": "read_file", "args": ["app.py"]}},
            "→ read_file('app.py')\n",
        ),
        ({"kind": "ToolResult", "payload": {"ok": True, "output": "abcdef"}}, "← ok (8 bytes)\n"),
        ({"kind": "ToolResult", "payload": {"ok": False, "error": "boom"}}, "← FAIL: boom\n"),
    ],
    ids=["call", "result", "failure"],
)
def test_a_tools_work_goes_to_standard_error(
    event: dict[str, Any], line: str, capsys: pytest.CaptureFixture[str]
) -> None:
    chat_stream.render_stream_line(event)

    assert capsys.readouterr() == ("", line)


@pytest.mark.parametrize("kind", ["FinalAnswer", "substrate.ProducerStarted"])
def test_a_final_answer_and_the_lifecycle_are_not_drawn(
    kind: str, capsys: pytest.CaptureFixture[str]
) -> None:
    chat_stream.render_stream_line({"kind": kind, "payload": {"text": "42"}})

    assert capsys.readouterr() == ("", "")


def test_verbose_names_the_lifecycle_events(capsys: pytest.CaptureFixture[str]) -> None:
    chat_stream.render_stream_line(
        {"kind": "substrate.ProducerStarted", "payload": {}}, verbose=True
    )

    assert capsys.readouterr() == ("", "[substrate] substrate.ProducerStarted\n")


def _drawn_within(capsys: pytest.CaptureFixture[str], seconds: float) -> str:
    deadline = time.monotonic() + seconds
    drawn = ""
    while not drawn and time.monotonic() < deadline:
        drawn = capsys.readouterr().out
        time.sleep(0.05)
    return drawn


@pytest.mark.timeout(30)
def test_the_reply_of_a_running_turn_is_drawn_from_the_stream(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    stop_event = threading.Event()
    with served_daemon(tmp_path):
        session = daemon_client.create_session(driver="deterministic", workspace=str(tmp_path))
        session_id = session["session_id"]
        stream = threading.Thread(
            target=chat_stream.sse_stream, args=(session_id, stop_event), daemon=True
        )
        stream.start()
        time.sleep(0.3)
        try:
            outcome = daemon_client.turn(session_id, "hello", timeout=30.0)
            drawn = _drawn_within(capsys, 5.0)
        finally:
            stop_event.set()
            stream.join(timeout=3)

    assert outcome["status"] == "parked"
    assert "stub[" in drawn
```

3. The baselines:

```
uv run --project . python scripts/check_complexity.py --prune
perl -ni -e 'print unless m{"substrate-ui/(command_line/chat_stream|tests/orchestration/command_line/test_chat_loop)\.py"}' scripts/baselines/names.json
```

### Content assertions

- `sh -c '! grep -nE "except Exception|^ +import " command_line/chat_stream.py'`
- `sh -c '! grep -n "chat_stream" scripts/complexity_baseline.json scripts/baselines/names.json'`
- `uv run --project . python -c 'import json, subprocess; read = lambda text: {(e["path"], e["function"], e["complexity"]) for e in json.loads(text)["functions"]}; before = read(subprocess.run(["git", "show", "HEAD:scripts/complexity_baseline.json"], capture_output=True, text=True, check=True).stdout); assert before - read(open("scripts/complexity_baseline.json").read()) == {("command_line/chat_stream.py", "sse_stream", 11)}'`
- `python3 -c 'import json; json.load(open("scripts/baselines/names.json"))'`

### Command exit codes

- `uv run --project . ruff check command_line tests/orchestration/command_line` returns 0
- `uv run --project . ruff format --check command_line tests/orchestration/command_line` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,PT011 command_line/chat_stream.py tests/orchestration/command_line/test_chat_loop.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check command_line/chat_stream.py tests/orchestration/command_line/test_chat_loop.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_complexity.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/command_line tests/orchestration/session/test_kind_names.py tests/orchestration/test_modules_import_alone.py -q -p no:cacheprovider` returns 0

## observation contract

`test_the_reply_of_a_running_turn_is_drawn_from_the_stream` follows a served daemon while a turn runs. `test_chat_last_reply.py` runs the whole verb as a process, and reads the reply on its standard output.

## rules

- 13: one behavior for each kind of event is Strategy, a table of functions.
- 14: one function asks and reads, one finds the events, one draws.
- 18: `_events` takes blocks and gives events, and touches no connection.
- 19: a connection fails with `OSError` or `HTTPException`, and those are caught. Another fault reaches the thread's report, where it was swallowed.
- 21: the test reads the two outputs a person sees, and replaces no function of `click` or `rich`.

## done criteria

Neither file catches every exception, and no test replaces `click.echo`.

## notes

The size of a result was measured with a way out for what JSON cannot hold. Each payload comes from `json.loads`, so that way was never taken, and it goes.

`check_complexity.py --prune` also writes the entries in the order of their paths, so the diff of that file is longer than its change. The assertion compares what it holds.

`FinalAnswer` had a branch that did nothing. Without it the kind is in no table and draws nothing, and a test holds that.

Two tests become seven cases, and each assertion of the old ones is in one: the reply, the three lines of a tool, the two kinds not drawn, the lifecycle when asked for, and the stream.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] The module and its test, one concept.
