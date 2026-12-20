---
id: 439
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 439 — the chat loop names its steps

*Committed in substrate-ui.*

## scope

In `command_line/chat.py` `run_loop` starts the stream, answers the signals, takes the lines and waits for the last reply, and each of these is a function. It takes the session's id and its label, where `_repl` took the daemon's answer. `test_chat_last_reply.py` calls it by that public name.

## prerequisites

- 421 (changes `tests/orchestration/command_line/test_chat_last_reply.py`)
- 432, 433, 437, 438 (change `command_line/chat.py` and what it calls)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `command_line/chat.py`, as card 438 leaves it
- `command_line/chat_stream.py`, as card 437 leaves it
- `tests/orchestration/command_line/test_chat_last_reply.py`, as card 421 leaves it
- `tests/orchestration/command_line/test_chat_signals.py`, `test_chat.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- SIGINT interrupts a turn that runs, and between turns only says how to leave. SIGHUP leaves the session parked and exits 0. The end of input ends the session.
- A refused turn prints its line and the loop goes on. A daemon that is gone ends the loop, and the session is not taken for ended.
- `SUBSTRATE_SESSION` holds the label before the first line is read.
- After a session ended, the loop waits up to `STREAM_DRAIN_SECONDS` for the stream.

## artifact contract

### Files created

- none

### Files modified

- `command_line/chat.py`
- `tests/orchestration/command_line/test_chat_last_reply.py`
- `scripts/complexity_baseline.json` and `scripts/baselines/names.json`, the entries of `chat.py`
- `WORKING_AGREEMENT.md`, one row

### Edits

1. **`command_line/chat.py`**. The imports, from `from __future__` to the first blank line below `SessionStatus`. New:

```python
from __future__ import annotations

import os
import signal
import threading
from collections.abc import Callable
from enum import StrEnum
from pathlib import Path
from types import FrameType
from typing import Any

import click

from command_line import configuration, daemon_client
from command_line.chat_stream import sse_stream
from command_line.console import EXIT_CONFIG, EXIT_OK, console
from command_line.daemon import ensure_daemon_running
from command_line.exceptions import DaemonError, DaemonNotRunningError
from launch.catalog import load_manifests
from substrate import narrate, read_record
from substrate.record.replay import assert_replayable
from topologies.session.session_management.session_catalog.manifest import SessionStatus
```

The function goes:

```python
def _readline_with_interrupt(prompt: str = "> ") -> str:
    return input(prompt)


```

`_end_session_at_end_of_input` and `_repl`, the two whole functions, give way to these:

```python
def _end_session(session_id: str) -> bool:
    try:
        daemon_client.end_session(session_id, source="user_end")
    except DaemonError as exc:
        console.print(f"[repl] end failed: HTTP {exc.status}: {exc.body}")
        return False
    except DaemonNotRunningError as exc:
        console.print(f"[repl] daemon unreachable at end: {exc}")
        return False
    return True


def _interrupt_turn(session_id: str) -> None:
    try:
        daemon_client.interrupt(session_id, max_wait_ms=3000)
    except DaemonError as exc:
        console.print(f"[repl] interrupt failed: HTTP {exc.status}: {exc.body}")
    except DaemonNotRunningError as exc:
        console.print(f"[repl] daemon unreachable: {exc}")


def _answer_signals(
    session_id: str, label: str, turn_in_flight: threading.Event, stop_event: threading.Event
) -> None:
    def interrupt(_number: int, _frame: FrameType | None) -> None:
        if turn_in_flight.is_set():
            _interrupt_turn(session_id)
        else:
            console.print("(no turn in flight; type /exit or press Ctrl+D to end)")

    def hang_up(_number: int, _frame: FrameType | None) -> None:
        stop_event.set()
        console.print(f"[repl] SIGHUP; {label} stays parked")
        raise SystemExit(EXIT_OK)

    signal.signal(signal.SIGINT, interrupt)
    if hasattr(signal, "SIGHUP"):
        signal.signal(signal.SIGHUP, hang_up)


def _status_after_turn(
    session_id: str, text: str, context: dict[str, Any] | None, turn_in_flight: threading.Event
) -> str | None:
    turn_in_flight.set()
    try:
        return daemon_client.turn(session_id, text, context=context).get("status")
    except DaemonError as exc:
        console.print(f"[repl] turn failed: HTTP {exc.status}: {exc.said}")
        return None
    finally:
        turn_in_flight.clear()


def _take_lines(session_id: str, turn_in_flight: threading.Event) -> bool:
    router = SlashRouter(session_id)
    while True:
        try:
            line = input("> ")
        except EOFError:
            return _end_session(session_id)
        except KeyboardInterrupt:
            continue
        if not line.strip() or router.route(line):
            continue
        try:
            status = _status_after_turn(session_id, line, router.take_context(), turn_in_flight)
        except DaemonNotRunningError as exc:
            console.print(f"[repl] daemon unreachable: {exc}")
            return False
        if status == SessionStatus.ENDED:
            return True


def run_loop(session_id: str, label: str, *, verbose: bool = False) -> None:
    stop_event = threading.Event()
    turn_in_flight = threading.Event()
    stream = threading.Thread(
        target=sse_stream, args=(session_id, stop_event), kwargs={"verbose": verbose}, daemon=True
    )
    stream.start()
    _answer_signals(session_id, label, turn_in_flight, stop_event)
    os.environ["SUBSTRATE_SESSION"] = label
    try:
        if _take_lines(session_id, turn_in_flight):
            stream.join(timeout=STREAM_DRAIN_SECONDS)
    finally:
        stop_event.set()
```

The function `chat` and all below it, under its decorators. New:

```python
def chat(
    driver: str | None,
    name: str | None,
    workspace: str | None,
    seed: str | None,
    *,
    verbose: bool,
) -> None:
    defaults = configuration.defaults()
    folder = workspace or defaults.workspace
    if not folder.startswith("~"):
        folder = os.path.abspath(folder)
    ensure_daemon_running()
    try:
        session = daemon_client.create_session(
            driver=driver or defaults.driver, name=name, workspace=folder, seed_text=seed
        )
    except DaemonError as exc:
        console.print(f"[config] create session failed: HTTP {exc.status}: {exc.body}")
        raise SystemExit(EXIT_CONFIG) from exc
    except DaemonNotRunningError as exc:
        console.print(f"[config] daemon unreachable after auto-launch: {exc}")
        raise SystemExit(EXIT_CONFIG) from exc
    session_id = str(session["session_id"])
    label = str(session.get("name") or session_id)
    click.echo(session_id)
    console.print(f"[session] {label} record={session['record']}")
    run_loop(session_id, label, verbose=verbose)
```

2. **`tests/orchestration/command_line/test_chat_last_reply.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""What `chat` prints of a turn: the last reply at the end of input and at `/exit`, the line for a
refused turn, and the limit on waiting for a stream that does not end."""

from __future__ import annotations

import builtins
import os
import subprocess
import sys
import time
from pathlib import Path
from typing import Any

import pytest

from command_line import chat, daemon_client
from command_line.exceptions import DaemonError
from served_daemon import served_daemon

REPOSITORY = Path(__file__).resolve().parents[3]


def _run_chat_process(typed: str, workspace: Path) -> subprocess.CompletedProcess[str]:
    environment = {**os.environ, "PYTHONPATH": str(REPOSITORY)}
    return subprocess.run(
        [
            sys.executable,
            "-m",
            "command_line",
            "chat",
            "deterministic",
            "--workspace",
            str(workspace),
        ],
        input=typed,
        capture_output=True,
        text=True,
        timeout=60,
        cwd=REPOSITORY,
        env=environment,
        check=False,
    )


@pytest.fixture
def typed_hello(monkeypatch: pytest.MonkeyPatch) -> None:
    waiting = ["hello"]

    def read(_prompt: str) -> str:
        if not waiting:
            raise EOFError
        return waiting.pop()

    monkeypatch.setattr(builtins, "input", read)


@pytest.mark.timeout(120)
@pytest.mark.parametrize(
    "typed", ["hello there\n", "hello there\n/exit\n"], ids=["end-of-input", "exit"]
)
def test_piped_input_that_ends_at_once_prints_the_reply(tmp_path: Path, typed: str) -> None:
    with served_daemon(tmp_path / "sessions"):
        for _ in range(3):
            finished = _run_chat_process(typed, tmp_path)
            assert finished.returncode == 0
            assert "stub[" in finished.stdout


def test_turn_raises_for_a_refused_status(tmp_path: Path) -> None:
    with served_daemon(tmp_path / "sessions"):
        session = daemon_client.create_session(driver="deterministic", workspace=str(tmp_path))
        daemon_client.delete_session(session["session_id"])
        with pytest.raises(DaemonError) as raised:
            daemon_client.turn(session["session_id"], "hello", timeout=30.0)
    assert raised.value.status == 410
    assert raised.value.body["status"] == "ended"


def test_a_refused_turn_prints_its_status_and_error(
    tmp_path: Path, typed_hello: None, capsys: pytest.CaptureFixture[str]
) -> None:
    with served_daemon(tmp_path / "sessions"):
        session = daemon_client.create_session(driver="deterministic", workspace=str(tmp_path))
        daemon_client.delete_session(session["session_id"])
        chat.run_loop(session["session_id"], "deleted")
    assert "turn failed: HTTP 410" in capsys.readouterr().err


def _damage_line(record: Path, number: int) -> None:
    segment = next(record.glob("events-*.open.jsonl"))
    lines = segment.read_bytes().split(b"\n")
    damaged = bytearray(lines[number])
    damaged[len(damaged) // 2] ^= 1
    lines[number] = bytes(damaged)
    segment.write_bytes(b"\n".join(lines))


def test_a_turn_refused_for_a_damaged_record_prints_the_detail_in_words(
    tmp_path: Path, typed_hello: None, capsys: pytest.CaptureFixture[str]
) -> None:
    with served_daemon(tmp_path / "sessions"):
        session = daemon_client.create_session(driver="deterministic", workspace=str(tmp_path))
        daemon_client.turn(session["session_id"], "first", timeout=30.0)
        _damage_line(Path(session["record"]), 12)
        chat.run_loop(session["session_id"], "damaged")
    shown = capsys.readouterr().err
    assert "turn failed: HTTP 410: This session's record is damaged at seq 12." in shown
    assert "{" not in shown


@pytest.mark.timeout(30)
def test_the_loop_leaves_within_the_limit_when_the_stream_never_ends(
    tmp_path: Path, typed_hello: None, monkeypatch: pytest.MonkeyPatch
) -> None:
    asked: list[float] = []

    def leave_it_running(session_id: str, *, source: str) -> dict[str, Any]:
        asked.append(time.monotonic())
        return {}

    monkeypatch.setattr(daemon_client, "end_session", leave_it_running)
    monkeypatch.setattr(chat, "STREAM_DRAIN_SECONDS", 0.5)
    with served_daemon(tmp_path / "sessions"):
        session = daemon_client.create_session(driver="deterministic", workspace=str(tmp_path))
        daemon_client.turn(session["session_id"], "first", timeout=30.0)
        chat.run_loop(session["session_id"], "never-ends")
        waited = time.monotonic() - asked[0]
    assert 0.4 <= waited < 5
```

3. The baselines. Both entries of `chat.py` go:

```
uv run --project . python scripts/check_complexity.py --prune
perl -ni -e 'print unless m{"substrate-ui/command_line/chat\.py"}' scripts/baselines/names.json
```

4. **`WORKING_AGREEMENT.md`**, the row of the `chat` verb. Old:

```
(`chat`, `SlashRouter`, `SlashCommand`, `ListTarget`)
```

New:

```
(`chat`, `run_loop`, `SlashRouter`, `SlashCommand`, `ListTarget`)
```

### Content assertions

- `sh -c '! git grep -nP "\b_repl\b|_readline_with_interrupt" -- "*.py" scripts/complexity_baseline.json ":(exclude)_deprecated" ":(exclude)runs" ":(exclude)process"'`
- `sh -c '! grep -n "command_line/" scripts/complexity_baseline.json'`
- `python3 -c 'import json; json.load(open("scripts/baselines/names.json"))'`

### Command exit codes

- `uv run --project . ruff check command_line tests/orchestration/command_line` returns 0
- `uv run --project . ruff format --check command_line tests/orchestration/command_line` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,PT011 command_line/chat.py tests/orchestration/command_line/test_chat_last_reply.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check command_line/chat.py tests/orchestration/command_line/test_chat_last_reply.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_complexity.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/command_line tests/orchestration/test_modules_import_alone.py -q -p no:cacheprovider` returns 0

## observation contract

`test_chat_signals.py` sends this process a real SIGINT during a turn and between turns, and a real SIGHUP, and reads what the served daemon was asked and the state of the session. `test_chat_last_reply.py` runs the verb as a process three times for each way to end, and finds the reply on its standard output.

## rules

- 14: `run_loop` names the steps, and each step does one. A bad line goes on before the turn is sent.
- 18: the loop is handed the id and the label, and no answer of the daemon.
- 19: each error is caught where it decides something: a refusal lets the loop go on, a daemon that is gone ends it.
- 20: the loop owns the stream's thread: it waits for it when the session ended and stops it in every case.
- 21: the tests type a line and read the terminal. The stream that never ends is a real one, of a session nobody ended.

## done criteria

No function of `command_line/` is over the limit of complexity, and its tests call no private name.

## notes

The two lines of card 438 that catch every error keep their `noqa`, each with its reason.

`_readline_with_interrupt` only called `input`. The tests of the signals already replace `input`.

The test of the limit replaced the stream with a wait. It measured from the start of the loop; this one measures from the moment the session was asked to end, which is when the limit begins.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] The module and its test, one concept.
