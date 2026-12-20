---
id: 626
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 626 — a sign-in is a type

*Committed in substrate-ui.*

## scope

`backend/drivers/login.py` holds two classes. `SignIn` is one login command running in a terminal: its output, its end and its exit code. `SignIns` is the table of them, with its lock. The dict of seven keys goes, and the routes ask a `SignIn` for what they need.

## prerequisites

- 501 (changes `login.py`, `routes.py` and two of the tests)
- 601, 611 (the paths, and the routes that call these functions)
- 617, 618 (change the tests and `app_state.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `backend/drivers/login.py`, `backend/drivers/routes.py`, as card 501 leaves them
- `backend/app_state.py`, `backend/waits.py`, `backend/exchange.py`
- `tests/test_pty_routes_characterization.py`, `tests/test_daemon_descriptor_bound.py`, `tests/test_server_security_boundary_110.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Each of the seven routes keeps its answer, its codes and its texts. `sid` stays the key of the start's answer.
- A sign-in keeps the last 512 KiB of its output while its command runs, and adds what one last read gives after the command's end. It leaves the table 60 seconds after its end, or at its close.
- A close sends SIGTERM to the command's process group, and to the command alone when the group cannot be found.
- `waits.readable_within` is still called through its module, which a test replaces.

## artifact contract

### Files created

- none

### Files modified

- `backend/drivers/login.py`, `backend/drivers/routes.py`, each whole
- `backend/app_state.py`, two lines and three imports
- the three tests
- `scripts/baselines/names.json`, `scripts/complexity_baseline.json`
- `WORKING_AGREEMENT.md`, two rows

### Edits

1. **`backend/drivers/login.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Signing in to a driver: its login command in a terminal, and whether it is signed in."""

from __future__ import annotations

import contextlib
import os
import pty
import signal
import subprocess
import threading
import uuid
from collections.abc import Callable, Iterator
from typing import Any

import msgspec
from msgspec import Struct

from backend import waits
from topologies.session.model_drivers.cli_catalog import KNOWN_CLI_ADAPTERS

_CLI_PTY_MAX_BUFFER = 512 * 1024
_CLI_PTY_LINGER_S = 60.0
_WAIT_FOR_OUTPUT_S = 0.2
_READ_BYTES = 4096
_LAST_READ_BYTES = 65536


def _claude_is_signed_in(printed: str, _said: str) -> bool:
    try:
        return bool(msgspec.json.decode(printed.encode()).get("loggedIn"))
    except msgspec.DecodeError:
        return False


def _is_not_signed_out(_printed: str, said: str) -> bool:
    return "Not logged in" not in said


_IS_SIGNED_IN: dict[str, Callable[[str, str], bool]] = {
    "claude": _claude_is_signed_in,
    "codex": _is_not_signed_out,
    "cursor-agent": _is_not_signed_out,
}

_LOGIN_ENVIRONMENT: dict[str, dict[str, str]] = {"cursor-agent": {"NO_OPEN_BROWSER": "1"}}


def cli_status(cli_name: str, timeout: float = 5.0) -> dict[str, Any]:
    driver = KNOWN_CLI_ADAPTERS.get(cli_name)
    if driver is None:
        return {"authed": None, "raw": "", "detail": "unknown cli"}
    if not driver.status_command:
        return {"authed": None, "raw": "", "detail": "no status_command"}
    if not isinstance(driver.status_command, tuple):
        raise TypeError(f"cli {cli_name!r}: status_command must be an argv list")
    try:
        probe = subprocess.run(
            driver.status_command, capture_output=True, text=True, timeout=timeout
        )
    except subprocess.TimeoutExpired:
        return {"authed": False, "raw": "", "detail": "status probe timed out"}
    except FileNotFoundError:
        return {"authed": False, "raw": "", "detail": "cli binary not found"}
    combined = (probe.stdout + probe.stderr).strip()
    is_signed_in = _IS_SIGNED_IN.get(cli_name)
    if is_signed_in is None:
        return {"authed": None, "raw": combined, "detail": "no parser"}
    return {"authed": is_signed_in(probe.stdout, combined), "raw": combined}


def _login_command(cli_name: str) -> tuple[str, ...]:
    driver = KNOWN_CLI_ADAPTERS.get(cli_name)
    if driver is None:
        raise ValueError(f"unknown cli {cli_name!r}")
    if not driver.login_command:
        raise ValueError(f"cli {cli_name!r} has no login_command")
    if not isinstance(driver.login_command, tuple):
        raise TypeError(f"cli {cli_name!r}: login_command must be an argv list")
    return driver.login_command


class SignInOutput(Struct, frozen=True):
    data: bytes
    ended: bool
    exit_code: int | None


class SignIn:
    def __init__(self, cli_name: str) -> None:
        command = _login_command(cli_name)
        self.cli_name = cli_name
        self._lock = threading.Lock()
        self._output = bytearray()
        self._ended = False
        self._exit_code: int | None = None
        self._terminal, command_side = pty.openpty()
        os.set_blocking(self._terminal, False)
        self._process = subprocess.Popen(
            command,
            stdin=command_side,
            stdout=command_side,
            stderr=command_side,
            env={**os.environ, **_LOGIN_ENVIRONMENT.get(cli_name, {})},
            start_new_session=True,
        )
        os.close(command_side)

    def output_after(self, count: int) -> SignInOutput:
        with self._lock:
            return SignInOutput(bytes(self._output[count:]), self._ended, self._exit_code)

    def write(self, data: bytes) -> bool:
        with self._lock:
            if self._ended:
                return False
        try:
            os.write(self._terminal, data)
        except OSError:
            return False
        return True

    def stop(self) -> None:
        if self._process.poll() is not None:
            return
        try:
            os.killpg(os.getpgid(self._process.pid), signal.SIGTERM)
        except OSError:
            with contextlib.suppress(OSError):
                self._process.terminate()

    def keep_output_to_its_end(self) -> None:
        with contextlib.suppress(OSError, ValueError):
            self._keep_output()
        exit_code = self._process.wait()
        with self._lock:
            self._ended = True
            self._exit_code = exit_code
        with contextlib.suppress(OSError):
            os.close(self._terminal)

    def _keep_output(self) -> None:
        while True:
            if waits.readable_within(self._terminal, _WAIT_FOR_OUTPUT_S):
                chunk = self._read(_READ_BYTES)
                if not chunk:
                    return
                with self._lock:
                    self._output += chunk
                    del self._output[:-_CLI_PTY_MAX_BUFFER]
            if self._process.poll() is not None:
                rest = self._read(_LAST_READ_BYTES)
                with self._lock:
                    self._output += rest
                return

    def _read(self, most: int) -> bytes:
        try:
            return os.read(self._terminal, most)
        except OSError:
            return b""


class SignIns:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._kept: dict[str, SignIn] = {}

    def __iter__(self) -> Iterator[str]:
        with self._lock:
            return iter(list(self._kept))

    def start(self, cli_name: str) -> str:
        sign_in = SignIn(cli_name)
        sign_in_id = uuid.uuid4().hex
        with self._lock:
            self._kept[sign_in_id] = sign_in
        threading.Thread(
            target=self._follow,
            args=(sign_in_id, sign_in),
            daemon=True,
            name=f"cli-pty-{sign_in_id}",
        ).start()
        return sign_in_id

    def find(self, cli_name: str, sign_in_id: str) -> SignIn | None:
        with self._lock:
            sign_in = self._kept.get(sign_in_id)
        return sign_in if sign_in is not None and sign_in.cli_name == cli_name else None

    def close(self, sign_in_id: str) -> bool:
        sign_in = self._forget(sign_in_id)
        if sign_in is None:
            return False
        sign_in.stop()
        return True

    def _follow(self, sign_in_id: str, sign_in: SignIn) -> None:
        sign_in.keep_output_to_its_end()
        forget_later = threading.Timer(_CLI_PTY_LINGER_S, self._forget, (sign_in_id,))
        forget_later.daemon = True
        forget_later.start()

    def _forget(self, sign_in_id: str) -> SignIn | None:
        with self._lock:
            return self._kept.pop(sign_in_id, None)
```

2. **`backend/drivers/routes.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The driver routes: sign-in in a terminal, sign-out, whether one is signed in, and the models."""

from __future__ import annotations

import base64
import contextlib
import subprocess
import time

import msgspec

from backend.drivers.login import cli_status
from backend.exchange import Exchange
from topologies.session.model_drivers.cli_catalog import KNOWN_CLI_ADAPTERS
from topologies.session.model_drivers.roster import agent_models

_STREAM_POLL_S = 0.15
_LOGOUT_TIMEOUT_S = 15


def _no_sign_in(cli_name: str, sign_in_id: str) -> str:
    return f"unknown pty session {sign_in_id!r} for cli {cli_name!r}"


def cli_pty_start_endpoint(exchange: Exchange, cli_name: str) -> None:
    try:
        sign_in_id = exchange.app.sign_ins.start(cli_name)
    except ValueError as exc:
        exchange.error(400, str(exc))
        return
    except FileNotFoundError:
        exchange.error(404, f"cli {cli_name!r} binary not found")
        return
    exchange.json({"sid": sign_in_id, "cli": cli_name})


def cli_pty_stream_endpoint(exchange: Exchange, cli_name: str, sign_in_id: str) -> None:
    sign_in = exchange.app.sign_ins.find(cli_name, sign_in_id)
    if sign_in is None:
        exchange.error(404, _no_sign_in(cli_name, sign_in_id))
        return
    exchange.begin_stream()
    sent = 0
    with contextlib.suppress(OSError):
        while True:
            output = sign_in.output_after(sent)
            if output.data:
                exchange.wfile.write(b"data: " + base64.b64encode(output.data) + b"\n\n")
                exchange.wfile.flush()
                sent += len(output.data)
            if output.ended:
                ending = msgspec.json.encode({"exit_code": output.exit_code})
                exchange.wfile.write(b"event: exit\ndata: " + ending + b"\n\n")
                exchange.wfile.flush()
                return
            time.sleep(_STREAM_POLL_S)


def cli_pty_stdin_endpoint(exchange: Exchange, cli_name: str, sign_in_id: str) -> None:
    sign_in = exchange.app.sign_ins.find(cli_name, sign_in_id)
    if sign_in is None:
        exchange.error(404, _no_sign_in(cli_name, sign_in_id))
        return
    length = exchange.declared_length()
    data = exchange.rfile.read(length) if length > 0 else b""
    exchange.body_read = True
    written = sign_in.write(data)
    exchange.json({"ok": written, "wrote": len(data) if written else 0})


def cli_pty_close_endpoint(exchange: Exchange, cli_name: str, sign_in_id: str) -> None:
    if exchange.app.sign_ins.find(cli_name, sign_in_id) is None:
        exchange.error(404, _no_sign_in(cli_name, sign_in_id))
        return
    exchange.app.sign_ins.close(sign_in_id)
    exchange.json({"ok": True})


def cli_logout_endpoint(exchange: Exchange, cli_name: str) -> None:
    driver = KNOWN_CLI_ADAPTERS.get(cli_name)
    if driver is None:
        exchange.error(404, f"unknown cli {cli_name!r}")
        return
    if not driver.logout_command:
        exchange.error(400, f"cli {cli_name!r} has no logout_command")
        return
    if not isinstance(driver.logout_command, tuple):
        exchange.error(500, f"cli {cli_name!r}: logout_command must be an argv list")
        return
    try:
        logout = subprocess.run(
            driver.logout_command, capture_output=True, text=True, timeout=_LOGOUT_TIMEOUT_S
        )
    except (subprocess.TimeoutExpired, FileNotFoundError) as exc:
        exchange.error(500, f"logout failed: {exc}")
        return
    exchange.json(
        {
            "ok": logout.returncode == 0,
            "exit_code": logout.returncode,
            "stdout": logout.stdout,
            "stderr": logout.stderr,
        }
    )


def models_endpoint(exchange: Exchange) -> None:
    exchange.json(agent_models(exchange.app.cli_versions, exchange.app.ollama_probe))


def cli_status_endpoint(exchange: Exchange, cli_name: str) -> None:
    exchange.json(cli_status(cli_name))
```

3. **`backend/app_state.py`**. Old:

```python
        self.cli_pty_lock = threading.Lock()
        self.cli_pty_sessions: dict[str, dict[str, Any]] = {}
```

New:

```python
        self.sign_ins = SignIns()
```

Its imports, as card 618 leaves them. Old:

```python
import threading
from pathlib import Path
from typing import Any
```

New:

```python
from pathlib import Path
```

Old:

```python
from backend.application_services.owners import ProgramOwners
```

New:

```python
from backend.application_services.owners import ProgramOwners
from backend.drivers.login import SignIns
```

4. **`tests/test_pty_routes_characterization.py`**, in `_reap`. Old:

```python
    for sid in list(app.cli_pty_sessions):
        login.cli_pty_close(app, sid)
```

New:

```python
    for sign_in_id in app.sign_ins:
        app.sign_ins.close(sign_in_id)
```

5. **`tests/test_daemon_descriptor_bound.py`**, in the first test. Old:

```python
    sid = login.cli_pty_start(app, "descriptor-login")
    session = app.cli_pty_sessions[sid]
    try:
        master_fd = session["master_fd"]
        print(f"\npty master descriptor: {master_fd}")
        assert master_fd > ABOVE
        _wait_for(lambda: bytes(session["output_bytes"]).endswith(b"Enter code: "), "the prompt")
        assert login.cli_pty_write(app, sid, b"hello\n")
        _wait_for(lambda: session["closed"], "the drain reaching the child's end")
        output = bytes(session["output_bytes"])
        assert b"got: hello" in output, output
        print(f"descriptors watched: {sorted(set(watched))[:3]} ({len(watched)} waits)")
        assert watched and set(watched) == {master_fd}
    finally:
        login.cli_pty_close(app, sid)
```

New:

```python
    sign_in_id = app.sign_ins.start("descriptor-login")
    sign_in = app.sign_ins.find("descriptor-login", sign_in_id)
    assert sign_in is not None
    try:
        _wait_for(lambda: sign_in.output_after(0).data.endswith(b"Enter code: "), "the prompt")
        assert sign_in.write(b"hello\n")
        _wait_for(lambda: sign_in.output_after(0).ended, "the drain reaching the child's end")
        output = sign_in.output_after(0).data
        assert b"got: hello" in output, output
        print(f"\ndescriptors watched: {sorted(set(watched))[:3]} ({len(watched)} waits)")
        assert len(set(watched)) == 1
        assert min(watched) > ABOVE
    finally:
        app.sign_ins.close(sign_in_id)
```

This line goes, because nothing else in the file uses the name:

```python
from backend.drivers import login
```

In the docstring. Old:

```
called it on a pty master (`cli_pty_start._drain`)
```

New:

```
called it on a pty master (`SignIn` of `backend/drivers/login.py`)
```

6. **`tests/test_server_security_boundary_110.py`**. Old:

```python
def test_a_closed_login_pty_leaves_the_table(app: server.App) -> None:
    proc = subprocess.Popen(["sleep", "30"], start_new_session=True)
    sid = "pty_test_110"
    with app.cli_pty_lock:
        app.cli_pty_sessions[sid] = {"proc": proc, "cli": "claude"}
    try:
        assert login.cli_pty_close(app, sid) is True
        assert sid not in app.cli_pty_sessions
        assert login.cli_pty_close(app, sid) is False
        proc.wait(timeout=5)
    finally:
        if proc.poll() is None:
            proc.kill()
```

New:

```python
def test_a_closed_login_pty_leaves_the_table(
    app: server.App, monkeypatch: pytest.MonkeyPatch
) -> None:
    sleeper = Driver(name="sleeper", login_command=("sleep", "30"))
    monkeypatch.setitem(cli_catalog.KNOWN_CLI_ADAPTERS, "sleeper", sleeper)
    sign_in_id = app.sign_ins.start("sleeper")
    sign_in = app.sign_ins.find("sleeper", sign_in_id)
    assert sign_in is not None
    assert app.sign_ins.close(sign_in_id) is True
    assert app.sign_ins.find("sleeper", sign_in_id) is None
    assert app.sign_ins.close(sign_in_id) is False
    deadline = time.monotonic() + 5
    while not sign_in.output_after(0).ended and time.monotonic() < deadline:
        time.sleep(0.02)
    assert sign_in.output_after(0).exit_code == -signal.SIGTERM
```

Old:

```python
from backend.drivers import login  # noqa: E402
```

New:

```python
from topologies.session.model_drivers import cli_catalog  # noqa: E402
from topologies.session.model_drivers.driver import Driver  # noqa: E402
```

Old:

```python
import subprocess
from pathlib import Path
```

New:

```python
import signal
import subprocess
import time
from pathlib import Path
```

Then:

```
uv run --project . ruff format backend/drivers backend/app_state.py tests/test_pty_routes_characterization.py tests/test_daemon_descriptor_bound.py tests/test_server_security_boundary_110.py
```

7. The baselines. Neither file declares an abbreviated name now, and no function of `login.py` is over the limit:

```
perl -ni -e 'print unless m{"substrate-ui/backend/drivers/(login|routes)\.py"}' scripts/baselines/names.json
uv run --project . python scripts/check_complexity.py --prune
```

8. **`WORKING_AGREEMENT.md`**, the row of `backend/drivers/login.py`. Old:

```
Interface: `cli_status`, `cli_pty_start`, `cli_pty_write`, `cli_pty_close`.
```

New:

```
Interface: `cli_status`; `SignIns` (`start`, `find`, `close`), the sign-ins kept, each by its id, until 60 seconds after its end, and the one writer of that table; `SignIn` (`cli_name`, `output_after`, `write`, `stop`), which keeps the last 512 KiB its command prints. `App.sign_ins` holds the one instance.
```

The row of `backend/app_state.py`. Old:

```
App retains its daemon-specific CLI pty lock/table and assay cache.
```

New:

```
App retains its sign-ins and its assay cache.
```

### Content assertions

- `sh -c '! git grep -nE "cli_pty_(lock|sessions|write)|output_bytes|master_fd" -- backend tests'`
- `sh -c '! grep -nE "\[\"(proc|lock|closed|exit_code|cli)\"\]" backend/drivers/login.py backend/drivers/routes.py'`
- `grep -q 'self.sign_ins = SignIns()' backend/app_state.py`
- `sh -c '! grep -n "backend/drivers/" scripts/complexity_baseline.json scripts/baselines/names.json'`

### Command exit codes

- `uv run --project . ruff check backend/drivers backend/app_state.py tests/test_pty_routes_characterization.py tests/test_daemon_descriptor_bound.py tests/test_server_security_boundary_110.py` returns 0
- `uv run --project . ruff format --check backend/drivers backend/app_state.py tests/test_pty_routes_characterization.py tests/test_daemon_descriptor_bound.py tests/test_server_security_boundary_110.py` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115 backend/drivers/login.py backend/drivers/routes.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check backend/drivers/login.py backend/drivers/routes.py` returns 0
- `uv run --project . mypy server.py backend topologies command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_complexity.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python scripts/check_private_imports.py` returns 0
- `uv run --project . python scripts/check_server_refs.py` returns 0
- `uv run --project . python -m pytest tests/test_pty_routes_characterization.py tests/test_daemon_descriptor_bound.py tests/test_server_security_boundary_110.py tests/test_handler_dispatch.py tests/orchestration/test_modules_import_alone.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. `test_pty_routes_characterization.py` signs in through the four routes of a served backend against a stand-in command, and pins each answer, the flood of 600 KiB, the close and the linger.

## rules

- 15: a `SignIn` is complete once made. No route reads its lock or its bytes.
- 12: `os.set_blocking` in place of two calls of `fcntl`.
- 16: a type with names in place of a dict of seven keys.
- 19: the two errors a wait on a descriptor raises, `OSError` and `ValueError`, in place of every `Exception`.
- 20: `SignIns` starts the thread that follows a sign-in, and the thread ends with the command.

## done criteria

No module but `login.py` knows how a sign-in is kept.

## notes

More than two files change because the table's two attributes stand on `App` and the routes and three tests read them.

The stream counted what it had sent by the length of the buffer. The buffer's length never falls, so the count by the bytes sent is the same number.

Three tests read or wrote the dict (C12). Each asks what it asked: the pty master numbered above 1100 is the one descriptor the drain waits on, a closed sign-in leaves the table and its command ends by SIGTERM, and no sign-in outlives its test.

An error that is neither `OSError` nor `ValueError` ended the drain in silence. It would be printed by the thread now. `selectors` and `os` raise no other for a descriptor.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One type and every reader of it, one concept.
