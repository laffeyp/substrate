---
id: 614
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 614 — the quit is given what it stops

*Committed in substrate-ui.*

## scope

In `backend/process.py` the quit is a class, `ServerQuit`, made with the program's stop and the servers to shut down, where six functions passed the app and both servers along. The open-file limit to ask for is worked out by a function of the limits found. `server.py` makes the one `ServerQuit`.

## prerequisites

- 613 (the counts, in `_shutdown_sequence`)
- 605 (changes one line of `server.py`)

## context_files

- `../standards/python-form.md`, rules 9, 15, 16, 18 and 20
- `../sdd-kit-3/AGENTS.md`
- `backend/process.py`, `backend/application_services/shutdown.py`
- `server.py`
- `tests/test_daemon_open_file_limit.py`, `tests/test_server_sigterm_109.py`, `tests/test_server_orphan_reaper_515.py`, `tests/test_quit_clocks_519.py`

## signal contract

### Emits

- none — behavior-preserving. `SERVER_STOPPED` fires once at a quit, before the servers are shut down.

### Consumes

- the files under `context_files`

### Invariants

- The first of SIGTERM and the app's death claims the quit, and arms the hard exit at 40 seconds.
- The order stays: the sweep, the line, the trace, its losses, the Unix-socket server, the TCP server.
- After the app's death the socket file goes and the process exits with 0, whatever failed.
- The handler of the signal writes one byte to a pipe and does nothing else.
- The four texts of the open-file limit stay. `OPEN_FILE_LIMIT_CAP`, `SHUTDOWN_HARD_DEADLINE_S`, `raise_open_file_limit`, `app_process_id` and `app_alive` keep their names.
- The threads keep their names, `shutdown-waiter` and the one Python makes from `_ppid_watchdog`, because `SERVER_UNCAUGHT` holds the name of a thread.

## artifact contract

### Files created

- none

### Files modified

- `backend/process.py`, `server.py`
- `scripts/baselines/names.json`, one entry
- `WORKING_AGREEMENT.md`, one row

### Edits

1. **`backend/process.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The server's process: its open-file limit, and its quit on SIGTERM or the app's death."""

from __future__ import annotations

import ctypes
import os
import resource
import signal
import sys
import threading
import time
from collections.abc import Sequence
from pathlib import Path
from socketserver import BaseServer
from types import FrameType

from backend.application_services.shutdown import ProgramStop
from backend.trace import TRACE
from signals_gen import Signal

OPEN_FILE_LIMIT_CAP = 10240
SHUTDOWN_HARD_DEADLINE_S = 40.0
_PER_SESSION_SECONDS = 10.0


def _kern_maxfilesperproc() -> int | None:
    if sys.platform != "darwin":
        return None
    value = ctypes.c_int(0)
    size = ctypes.c_size_t(ctypes.sizeof(value))
    found = ctypes.CDLL(None).sysctlbyname(
        b"kern.maxfilesperproc", ctypes.byref(value), ctypes.byref(size), None, ctypes.c_size_t(0)
    )
    return value.value if found == 0 else None


def _limit_text(limit: int) -> str:
    return "unlimited" if limit == resource.RLIM_INFINITY else str(limit)


def _limit_to_ask_for(hard: int, per_process: int | None) -> int:
    ceilings = [OPEN_FILE_LIMIT_CAP]
    if hard != resource.RLIM_INFINITY:
        ceilings.append(hard)
    if per_process is not None:
        ceilings.append(per_process)
    return min(ceilings)


def raise_open_file_limit() -> str:
    soft, hard = resource.getrlimit(resource.RLIMIT_NOFILE)
    per_process = _kern_maxfilesperproc()
    target = _limit_to_ask_for(hard, per_process)
    seen = (
        f"hard {_limit_text(hard)}, kern.maxfilesperproc "
        f"{_limit_text(per_process) if per_process is not None else 'n/a'}, "
        f"cap {OPEN_FILE_LIMIT_CAP}"
    )
    if soft == resource.RLIM_INFINITY or soft >= target:
        return f"open-file limit: soft {_limit_text(soft)}, unchanged ({seen})"
    try:
        resource.setrlimit(resource.RLIMIT_NOFILE, (target, hard))
    except (ValueError, OSError) as error:
        return f"open-file limit: soft {soft}, raise to {target} failed: {error} ({seen})"
    after, _ = resource.getrlimit(resource.RLIMIT_NOFILE)
    return f"open-file limit: soft {soft} -> {after} ({seen})"


def app_process_id() -> int | None:
    try:
        return int(os.environ.get("SUBSTRATE_PARENT_PID", "") or 0) or None
    except ValueError:
        return None


def app_alive(app_pid: int | None) -> bool:
    if app_pid is None:
        return True
    try:
        os.kill(app_pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True


def _say(text: str) -> None:
    try:
        print(text, flush=True)
    except OSError:
        pass


class ServerQuit:
    def __init__(self, program_stop: ProgramStop, servers: Sequence[BaseServer]) -> None:
        self._program_stop = program_stop
        self._servers = servers

    def on_sigterm(self) -> None:
        reading_end, writing_end = os.pipe()
        os.set_blocking(writing_end, False)

        def sigterm_handler(_number: int, _frame: FrameType | None) -> None:
            try:
                os.write(writing_end, b"T")
            except OSError:
                pass

        def shutdown_waiter() -> None:
            os.read(reading_end, 1)
            if self._claim_shutdown():
                self._shutdown_sequence()

        threading.Thread(target=shutdown_waiter, name="shutdown-waiter", daemon=True).start()
        signal.signal(signal.SIGTERM, sigterm_handler)

    def on_app_death(self, socket_path: Path) -> None:
        threading.Thread(
            target=self._ppid_watchdog,
            args=(socket_path, os.getppid(), app_process_id()),
            daemon=True,
        ).start()

    def _ppid_watchdog(
        self, socket_path: Path, parent_pid_at_start: int, app_pid: int | None
    ) -> None:
        while not self._program_stop.is_stopping():
            time.sleep(1)
            parent_pid = os.getppid()
            is_reparented = parent_pid != parent_pid_at_start and parent_pid == 1
            if is_reparented or not app_alive(app_pid):
                self._quit_with_the_app(socket_path, parent_pid_at_start)
                return

    def _quit_with_the_app(self, socket_path: Path, parent_pid_at_start: int) -> None:
        _say(
            f"parent process died (was {parent_pid_at_start}, now reparented to init); shutting down"
        )
        if not self._claim_shutdown():
            return
        try:
            self._shutdown_sequence()
            socket_path.unlink(missing_ok=True)
        finally:
            os._exit(0)

    def _claim_shutdown(self) -> bool:
        if not self._program_stop.begin_stopping():
            return False
        hard_exit = threading.Timer(SHUTDOWN_HARD_DEADLINE_S, os._exit, args=(0,))
        hard_exit.daemon = True
        hard_exit.start()
        return True

    def _shutdown_sequence(self) -> None:
        _say("SIGTERM received; ending sessions cleanly...")
        counts = self._program_stop.end_all_runs(per_session_timeout=_PER_SESSION_SECONDS)
        _say(
            f"shutdown: ended={counts.ended} "
            f"skipped_fresh={counts.skipped_fresh} "
            f"skipped_ended={counts.skipped_ended} "
            f"failed={counts.failed} busy={counts.busy} deferred={counts.deferred}"
        )
        TRACE.emit(
            Signal.SERVER_STOPPED,
            {
                "ended": counts.ended,
                "skipped": counts.skipped_fresh + counts.skipped_ended,
                "failed": counts.failed + counts.busy + counts.deferred,
            },
        )
        TRACE.flush_loss()
        for server in self._servers:
            server.shutdown()
```

2. **`server.py`**. Old:

```python
from backend.process import (
    SHUTDOWN_HARD_DEADLINE_S,
    app_alive,
    app_process_id,
    install_sigterm_quit,
    raise_open_file_limit,
    start_parent_watchdog,
)
```

New:

```python
from backend.process import (
    SHUTDOWN_HARD_DEADLINE_S,
    ServerQuit,
    app_alive,
    app_process_id,
    raise_open_file_limit,
)
```

Old:

```python
    install_sigterm_quit(app, srv, uds_srv)
    start_parent_watchdog(app, srv, uds_srv, uds_path)
```

New:

```python
    servers = [server for server in (uds_srv, srv) if server is not None]
    server_quit = ServerQuit(app.program_stop, servers)
    server_quit.on_sigterm()
    server_quit.on_app_death(uds_path)
```

3. **`scripts/baselines/names.json`**. The line goes:

```json
  "substrate-ui/backend/process.py": 2,
```

4. **`WORKING_AGREEMENT.md`**, the row of the process. Old:

```
`install_sigterm_quit(app, srv, uds_srv)`, `start_parent_watchdog(app, srv, uds_srv, uds_path)`; the servers typed `socketserver.BaseServer`, since `daemon.listeners` is a sibling layer.
```

New:

```
`ServerQuit(program_stop, servers)` with `on_sigterm()` and `on_app_death(socket_path)`; the servers typed `socketserver.BaseServer`, since `backend.listeners` is a sibling layer.
```

Old:

```
`_claim_shutdown` asks
```

New:

```
`ServerQuit` asks
```

### Content assertions

- `sh -c '! git grep -nE "install_sigterm_quit|start_parent_watchdog" -- "*.py" WORKING_AGREEMENT.md ":(exclude)_deprecated" ":(exclude)runs" ":(exclude)process" | grep -vE "^WORKING_AGREEMENT\.md:[0-9]+:\| 20[0-9]{2}-"'`
- The limit is the least of the ceilings that are known:

```
uv run --project . python -c '
import resource
from backend.process import OPEN_FILE_LIMIT_CAP as cap, _limit_to_ask_for as ask
assert [ask(resource.RLIM_INFINITY, None), ask(4096, None), ask(resource.RLIM_INFINITY, 512), ask(4096, 512)] == [cap, 4096, 512, 512]
'
```

### Command exit codes

- `uv run --project . ruff check backend/process.py server.py` returns 0
- `uv run --project . ruff format --check backend/process.py server.py` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select N999,D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,ANN401,N801,N802,N806,E722,BLE001,S110 backend/process.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check backend/process.py server.py` returns 0
- `uv run --project . mypy server.py backend topologies command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_private_imports.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python scripts/check_server_refs.py` returns 0
- `uv run --project . python -m pytest tests/test_server_sigterm_109.py tests/test_server_orphan_reaper_515.py tests/test_quit_stops_runs.py tests/test_quit_clocks_519.py tests/test_daemon_open_file_limit.py tests/test_second_daemon_refused.py tests/orchestration/test_modules_import_alone.py -q -p no:cacheprovider` returns 0

## observation contract

`test_server_sigterm_109.py` sends the signal to a real server, and `test_server_orphan_reaper_515.py` kills the app above one. Both read the lines it prints and how it exits. The lifecycle gates do the same to the packaged app at the close of the pass.

## rules

- 9: `ctypes` is imported at the top. It is in the standard library.
- 15: the quit holds what it stops, and no function passes three things along for another.
- 18: which limit to ask for is a function of numbers.
- 20: both threads belong to the one `ServerQuit`.

## done criteria

`server.py` says in four lines what can end it.

## notes

The line `parent process died …` and the line `SIGTERM received …` are both printed after the app's death, as today.

`os._exit` is named twice and bears an underscore, so `SLF001` is not asked of the file. `scripts/baselines/private_imports.json` holds the two, and they stay two.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept.
