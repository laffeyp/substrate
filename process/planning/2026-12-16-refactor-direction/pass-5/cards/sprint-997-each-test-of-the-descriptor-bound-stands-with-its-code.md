---
id: 997
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 997 — each test of the descriptor bound stands with its code

*Committed in substrate-ui.*

## scope

`test_daemon_descriptor_bound.py` checks three parts of the server: the terminal of a sign-in, the watch of a workspace, and the listener that refuses a connection. The watch's test goes to `tests/backend/workspace/`, the listener's two to the top of `tests/backend/`. The two fixtures the first two share go to `tests/backend/conftest.py`.

## prerequisites

- 501, 609, 612, 614, 616, 617, 626, 631, 645 (change the modules and the test)
- 946 (its place)
- 961, 965, 967, 971, 972 (change it again)
- 990 (changes `tests/backend/conftest.py`), 995 (writes `tests/support/watch_stream.py`)

## context_files

- `../standards/python-form.md`, rules 10, 12, 14 and 21
- `../sdd-kit-3/AGENTS.md`
- `tests/backend/drivers/test_daemon_descriptor_bound.py`
- `tests/backend/conftest.py`, `tests/support/watch_stream.py`, `tests/support/server_trace.py`, `tests/support/file_routes.py`
- `backend/waits.py`, `backend/listeners.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The four tests keep their names, their numbers and their assertions.
- A limit of open files that a test changes is put back when it ends.

## artifact contract

### Files created

- `tests/backend/workspace/test_watch_descriptor_bound.py`
- `tests/backend/test_refused_accepts.py`

### Files modified

- `tests/backend/drivers/test_daemon_descriptor_bound.py`
- `tests/backend/conftest.py`

### Edits

1. The names of the tests, before anything changes:

```
uv run --project . python -m pytest tests/backend --collect-only -q -p no:cacheprovider | sed -n 's/^tests[^:]*\.py:://p' | sort > "${TMPDIR:-/tmp}/tests-before-997.txt"
test -s "${TMPDIR:-/tmp}/tests-before-997.txt"
```

2. **`tests/backend/conftest.py`**. Its description, new:

```python
"""What the server's tests share: the app behind a server of its own, its sessions folder, its
applications, and descriptors numbered above 1100."""
```

With its imports, new:

```python
import contextlib
import os
import resource
from typing import TYPE_CHECKING

from backend import waits
```

Below the imports, new:

```python
if TYPE_CHECKING:
    from _typeshed import FileDescriptorLike

FILLERS = 1150
ABOVE = 1100
```

At its end, new:

```python


@pytest.fixture
def descriptor_bound() -> Iterator[int]:
    soft, hard = resource.getrlimit(resource.RLIMIT_NOFILE)
    wanted = min(4096, hard)
    if soft < wanted:
        resource.setrlimit(resource.RLIMIT_NOFILE, (wanted, hard))
    held: list[int] = []
    try:
        held = [os.open(os.devnull, os.O_RDONLY) for _ in range(FILLERS)]
        assert max(held) >= ABOVE, f"the fillers reached descriptor {max(held)} only"
        yield ABOVE
    finally:
        for descriptor in held:
            with contextlib.suppress(OSError):
                os.close(descriptor)
        resource.setrlimit(resource.RLIMIT_NOFILE, (soft, hard))


@pytest.fixture
def watched(monkeypatch: pytest.MonkeyPatch) -> list[int]:
    numbers: list[int] = []
    readable_within = waits.readable_within

    def note_and_wait(file: FileDescriptorLike, timeout: float) -> bool:
        numbers.append(file if isinstance(file, int) else file.fileno())
        return readable_within(file, timeout)

    monkeypatch.setattr(waits, "readable_within", note_and_wait)
    return numbers
```

3. **`tests/backend/drivers/test_daemon_descriptor_bound.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Checks that the server reads the terminal of a sign-in to its end when the terminal's descriptor
is numbered above 1100. The test opens 1,150 descriptors first."""

from __future__ import annotations

import os
import shlex
import sys
from pathlib import Path

import pytest
import server
from support.file_routes import wait_for

from topologies.session.model_drivers import cli_catalog
from topologies.session.model_drivers.driver import Driver

FAKE_CLI = Path(__file__).parents[2] / "fixtures" / "fake_cli.py"


@pytest.fixture
def echoing_login(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> str:
    name = "descriptor-login"
    folder = tmp_path / "bin"
    folder.mkdir()
    script = folder / name
    script.write_text(
        f"#!/bin/sh\nexec {shlex.quote(sys.executable)} {shlex.quote(str(FAKE_CLI))} echo\n"
    )
    script.chmod(0o755)
    monkeypatch.setenv("PATH", f"{folder}{os.pathsep}{os.environ['PATH']}")
    driver = Driver(name=name, login_command=(name,))
    monkeypatch.setitem(cli_catalog.KNOWN_CLI_ADAPTERS, name, driver)
    return name


def test_a_pty_master_numbered_above_1100_is_drained_to_its_end(
    app: server.App, descriptor_bound: int, watched: list[int], echoing_login: str
) -> None:
    sign_in_id = app.sign_ins.start(echoing_login)
    sign_in = app.sign_ins.find(echoing_login, sign_in_id)
    assert sign_in is not None
    try:
        wait_for(
            lambda: sign_in.output_after(0).data.endswith(b"Enter code: "), "the prompt", 15.0
        )
        assert sign_in.write(b"hello\n")
        wait_for(
            lambda: sign_in.output_after(0).ended, "the drain reaching the child's end", 15.0
        )
        output = sign_in.output_after(0).data
        assert b"got: hello" in output, output
        assert len(set(watched)) == 1
        assert min(watched) > descriptor_bound
    finally:
        app.sign_ins.close(sign_in_id)
```

4. **`tests/backend/workspace/test_watch_descriptor_bound.py`**, new:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Checks that the watch of a workspace reports changes, and notices that its reader is gone, on a
connection whose descriptors are numbered above 1100. The test opens 1,150 descriptors first."""

from __future__ import annotations

from pathlib import Path

import server
from signals_gen import Signal
from support.file_routes import open_session, traced_events, wait_for
from support.server_trace import trace_mark
from support.serving import serving
from support.watch_stream import open_watch, read_changes, read_ready


def test_a_watch_stream_on_a_socket_numbered_above_1100_reports_changes_and_ends_on_hangup(
    app: server.App, descriptor_bound: int, watched: list[int], tmp_path: Path
) -> None:
    workspace = tmp_path / "ws"
    workspace.mkdir()
    (workspace / "a.txt").write_text("a\n")
    with serving(app) as base:
        session_id = open_session(base, workspace)
        mark = trace_mark()
        with open_watch(base, session_id) as answer:
            assert answer.fileno() > descriptor_bound
            assert answer.status == 200
            read_ready(answer)
            (workspace / "b.txt").write_text("b\n")
            events = read_changes(
                answer, lambda seen: any(change["path"] == "b.txt" for change in seen)
            )
        changes = [change for event in events for change in event]
        assert {"path": "b.txt", "change": "created"} in changes
        wait_for(
            lambda: bool(traced_events(mark, session_id, Signal.FILES_WATCH_CLOSED)),
            "the watch noticing the client hung up",
            15.0,
        )
    assert watched
    assert min(watched) > descriptor_bound
```

5. **`tests/backend/test_refused_accepts.py`**, new:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Checks that the server says when it must refuse a connection: one line for a run of refusals, and
another for a new run after a success. One test gives the listener its errors; the other starts a
server with a limit of 128 open files and holds 200 connections."""

from __future__ import annotations

import contextlib
import errno
import os
import re
import resource
import socket
import socketserver
import subprocess
import sys
import threading
import time
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import NoReturn

import pytest
import server
from support.file_routes import wait_for
from support.serving import call

REPOSITORY = Path(__file__).resolve().parents[2]
SOFT_LIMIT = 128
HELD = 200
LAUNCHER = """\
import sys
sys.path.insert(0, {repository!r})
import server
server.raise_open_file_limit = lambda: "open-file limit: raise removed (planted)"
sys.argv = ["server.py", "--port", "0"]
server.main()
"""


def _failing_accept(code: int) -> Callable[[socketserver.TCPServer], NoReturn]:
    def get_request(_server: socketserver.TCPServer) -> NoReturn:
        raise OSError(code, os.strerror(code))

    return get_request


def _refuse_accepts(
    listener: server.AppHTTPServer, monkeypatch: pytest.MonkeyPatch, code: int, times: int
) -> None:
    with monkeypatch.context() as patch:
        patch.setattr(socketserver.TCPServer, "get_request", _failing_accept(code))
        for _ in range(times):
            with pytest.raises(OSError, match=os.strerror(code)):
                listener.get_request()


def _accept_once(listener: server.AppHTTPServer, monkeypatch: pytest.MonkeyPatch) -> None:
    with monkeypatch.context() as patch:
        patch.setattr(
            socketserver.TCPServer, "get_request", lambda _server: (object(), ("peer", 0))
        )
        listener.get_request()


def _line_count(printed: str) -> int:
    return len([line for line in printed.splitlines() if line.startswith("accept refused:")])


def test_a_run_of_refused_accepts_writes_one_line_and_a_new_run_after_a_success_writes_another(
    capsys: pytest.CaptureFixture[str], monkeypatch: pytest.MonkeyPatch, app: server.App
) -> None:
    soft = resource.getrlimit(resource.RLIMIT_NOFILE)[0]
    listener = server.AppHTTPServer(("127.0.0.1", 0), app)
    try:
        _refuse_accepts(listener, monkeypatch, errno.EMFILE, 500)
        first = capsys.readouterr().out
        assert _line_count(first) == 1, first
        assert "EMFILE" in first and f"soft {soft}" in first, first

        _accept_once(listener, monkeypatch)
        _refuse_accepts(listener, monkeypatch, errno.ENFILE, 3)
        second = capsys.readouterr().out
        assert _line_count(second) == 1 and "ENFILE" in second, second

        _refuse_accepts(listener, monkeypatch, errno.ECONNABORTED, 1)
        assert capsys.readouterr().out == ""
    finally:
        listener.server_close()


class LimitedServer:
    def __init__(self, folder: Path) -> None:
        home = folder / "home"
        home.mkdir()
        launcher = folder / "launch.py"
        launcher.write_text(LAUNCHER.format(repository=str(REPOSITORY)))
        self._lines: list[str] = []
        self._process = subprocess.Popen(
            [
                "/bin/sh",
                "-c",
                f'ulimit -S -n {SOFT_LIMIT} && exec "$0" "$@"',
                sys.executable,
                str(launcher),
            ],
            cwd=folder,
            env={
                **os.environ,
                "SUBSTRATE_HOME": str(home),
                "SUBSTRATE_DAEMON_SOCK": str(folder / "d.sock"),
            },
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
        )
        self._reader = threading.Thread(target=self._read, daemon=True)
        self._reader.start()

    def _read(self) -> None:
        assert self._process.stdout is not None
        for line in self._process.stdout:
            self._lines.append(line.rstrip())

    def lines_from(self, opening: str) -> list[str]:
        return [line for line in list(self._lines) if line.startswith(opening)]

    def refusals(self) -> list[str]:
        return self.lines_from("accept refused:")

    def port(self) -> int:
        found = re.match(r"substrate-ui port=(\d+)", self.lines_from("substrate-ui port=")[0])
        assert found is not None
        return int(found.group(1))

    def answers(self) -> bool:
        try:
            status, _ = call(
                "GET", f"http://127.0.0.1:{self.port()}/api/applications", timeout=3
            )
        except OSError:
            return False
        return status == 200

    def stop(self) -> None:
        if self._process.poll() is None:
            self._process.kill()
        self._process.wait(timeout=15)
        self._reader.join(timeout=5)


@pytest.fixture
def room_for_connections() -> Iterator[None]:
    soft, hard = resource.getrlimit(resource.RLIMIT_NOFILE)
    if soft < 1024:
        resource.setrlimit(resource.RLIMIT_NOFILE, (min(1024, hard), hard))
    yield
    resource.setrlimit(resource.RLIMIT_NOFILE, (soft, hard))


@pytest.fixture
def limited_server(tmp_path: Path) -> Iterator[LimitedServer]:
    started = LimitedServer(tmp_path)
    try:
        wait_for(lambda: bool(started.lines_from("substrate-ui port=")), "the port line", 60)
        wait_for(lambda: bool(started.lines_from("boot_scan:")), "the boot scan's end", 60)
        yield started
    finally:
        started.stop()


@contextlib.contextmanager
def _held_connections(port: int) -> Iterator[None]:
    held: list[socket.socket] = []
    try:
        for _ in range(HELD):
            held.append(socket.create_connection(("127.0.0.1", port), timeout=5))
        yield
    finally:
        for connection in held:
            connection.close()


@pytest.mark.usefixtures("room_for_connections")
def test_with_the_limit_forced_low_a_burst_of_refused_accepts_writes_exactly_one_line(
    limited_server: LimitedServer,
) -> None:
    port = limited_server.port()
    with _held_connections(port):
        wait_for(
            lambda: bool(limited_server.refusals()), "the daemon naming a refused accept", 15.0
        )
        time.sleep(1.5)
        burst = limited_server.refusals()
        assert len(burst) == 1, burst
        assert "EMFILE" in burst[0] and f"soft {SOFT_LIMIT}" in burst[0], burst[0]
    wait_for(limited_server.answers, "the daemon accepting again", 15.0)
    with _held_connections(port):
        wait_for(
            lambda: len(limited_server.refusals()) >= 2, "a second burst naming itself", 15.0
        )
        time.sleep(1.5)
        assert len(limited_server.refusals()) == 2, limited_server.refusals()
```

6. The baseline, the format, the new files known to git:

```
perl -ni -e 'print unless m{"substrate-ui/tests/backend/drivers/test_daemon_descriptor_bound\.py"}' scripts/checks/baselines/names.json
uv run --project . ruff format tests/backend
git add tests/backend
```

### Content assertions

- The same tests are collected, by name:

```
bash -c 'uv run --project . python -m pytest tests/backend --collect-only -q -p no:cacheprovider | sed -n "s/^tests[^:]*\.py:://p" | sort | diff "${TMPDIR:-/tmp}/tests-before-997.txt" -'
```

- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,PT011,F401,F811,F821 tests/backend/conftest.py tests/backend/test_refused_accepts.py tests/backend/drivers/test_daemon_descriptor_bound.py tests/backend/workspace/test_watch_descriptor_bound.py` returns 0

### Command exit codes

- `uv run --project . ruff check tests` returns 0
- `uv run --project . ruff format --check tests` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check` returns 0
- `uv run --project . python scripts/checks/check_names.py` returns 0
- `uv run --project . python -m pytest tests/backend/drivers/test_daemon_descriptor_bound.py tests/backend/workspace/test_watch_descriptor_bound.py tests/backend/test_refused_accepts.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior of the app. One test starts a real server under a limit of 128 open files.

## rules

- 10: a test stands in the folder of the module it checks.
- 14: the two long tests name their steps: a run of refusals, an accept, a burst that is held.
- 21: the fixtures open the descriptors and start the server; the tests say what they ask.

## done criteria

Each of the three files checks one part of the server.

## notes

`test_daemon_open_file_limit.py` starts a server under a limit too. Its launcher prints more and can leave the raise in, and it reads the server's lines as they come. The two change for different reasons, so they are not joined.

The lines a test printed for a person to read went to pytest's capture. They are gone: each number they showed is asserted.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file cut by what its tests check: one concept.
