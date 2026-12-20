---
id: 421
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 421 — the command line has a module of errors

*Committed in substrate-ui.*

## scope

`command_line/exceptions.py` holds the two errors of the daemon's client, `DaemonNotRunningError` and `DaemonError`. `daemon_client.py` defines none, and `chat.py`, `session.py` and one test take them from there.

## prerequisites

- 405, 412, 419 (change files of `command_line/` and the row of `WORKING_AGREEMENT.md`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/FORM-substrate-ui.md`, "Errors, internal code, tooling"
- `command_line/daemon_client.py`
- `command_line/chat.py`, `command_line/session.py`
- `tests/orchestration/command_line/test_chat_last_reply.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `DaemonError` keeps its `status`, its `body`, its `said` and its text.
- No printed text and no exit code changes.

## artifact contract

### Files created

- `command_line/exceptions.py`

### Files modified

- `command_line/daemon_client.py`
- by the command: `command_line/chat.py`, `command_line/session.py`, `tests/orchestration/command_line/test_chat_last_reply.py`, with one import each by hand
- `WORKING_AGREEMENT.md`, one row and a new one

### Edits

Line numbers are those of `c8944615`.

**`command_line/exceptions.py`**, the whole file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The errors of the command line's client: no daemon answers, or it answers with a refusal."""

from __future__ import annotations

from typing import Any


class DaemonNotRunningError(Exception):
    pass


class DaemonError(Exception):
    def __init__(self, status: int, body: dict[str, Any]) -> None:
        super().__init__(f"daemon returned {status}: {body}")
        self.status = status
        self.body = body

    @property
    def said(self) -> str:
        detail = self.body.get("detail")
        return detail if isinstance(detail, str) else str(self.body)
```

**`command_line/daemon_client.py`**, lines 12–32. Old:

```python
from pathlib import Path
from typing import Any


class DaemonNotRunning(Exception):
    pass


class DaemonError(Exception):
    def __init__(self, status: int, body: dict[str, Any]) -> None:
        super().__init__(f"daemon returned {status}: {body}")
        self.status = status
        self.body = body

    @property
    def said(self) -> str:
        detail = self.body.get("detail")
        return detail if isinstance(detail, str) else str(self.body)


class _UnixHTTPConnection(http.client.HTTPConnection):
```

New:

```python
from pathlib import Path
from typing import Any

from command_line.exceptions import DaemonError, DaemonNotRunningError


class _UnixHTTPConnection(http.client.HTTPConnection):
```

Lines 196–199. Old:

```python
__all__ = [
    "DaemonError",
    "DaemonNotRunning",
    "by_name",
```

New:

```python
__all__ = [
    "by_name",
```

**The imports**, by hand. `command_line/chat.py`, line 17. Old:

```python
from command_line.daemon import ensure_daemon_running
```

New:

```python
from command_line.daemon import ensure_daemon_running
from command_line.exceptions import DaemonError, DaemonNotRunningError
```

`command_line/session.py`, line 12. Old:

```python
from command_line.console import EXIT_CONFIG, EXIT_FAILED, console
```

New:

```python
from command_line.console import EXIT_CONFIG, EXIT_FAILED, console
from command_line.exceptions import DaemonError, DaemonNotRunningError
```

`tests/orchestration/command_line/test_chat_last_reply.py`, lines 15–17. Old:

```python
import pytest

from served_daemon import served_daemon
```

New:

```python
import pytest

from command_line.exceptions import DaemonError
from served_daemon import served_daemon
```

**The names:**

```
perl -pi -e 's/\bdaemon_client\.(?=Daemon(?:Error|NotRunning)\b)//g; s/\bDaemonNotRunning\b/DaemonNotRunningError/g' command_line/daemon_client.py command_line/chat.py command_line/session.py tests/orchestration/command_line/test_chat_last_reply.py
uv run --project . ruff format command_line tests/orchestration/command_line
```

**`WORKING_AGREEMENT.md`**, the row that begins `| The command line's client of the daemon |`. Old:

```
raises `DaemonError` for a status it does not expect;
```

New:

```
raises `DaemonError` (`command_line/exceptions.py`) for a status it does not expect;
```

Below that row, a new one:

```
| The errors of the command line: `DaemonNotRunningError`, `DaemonError` | `command_line/exceptions.py` | No daemon answers on the socket or on TCP; the daemon answers with a status the call does not expect, kept with its body. Writes no state. |
```

### Content assertions

- `sh -c '! git grep -nP "\bDaemonNotRunning\b|daemon_client\.Daemon" -- "*.py" ":(exclude)_deprecated" ":(exclude)runs" ":(exclude)process"'`
- `sh -c '! grep -nE "^class .*(Exception|Error)\)" command_line/daemon_client.py'`
- `uv run --project . python -c 'from command_line.exceptions import DaemonError as E; e = E(410, {"detail": "gone"}); assert (str(e), e.said, e.status) == ("daemon returned 410: {'"'"'detail'"'"': '"'"'gone'"'"'}", "gone", 410); assert E(500, {"error": "x"}).said == str({"error": "x"})'`

### Command exit codes

- `uv run --project . ruff check command_line tests/orchestration/command_line` returns 0
- `uv run --project . ruff format --check command_line tests/orchestration/command_line` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select N818,D100,D400,ANN401 command_line/exceptions.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check command_line/exceptions.py command_line/daemon_client.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/command_line tests/orchestration/test_modules_import_alone.py tests/test_server_composition_111.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. `test_chat_last_reply.py` reads the status, the body and the words of a refusal a served daemon gives.

## rules

- 6: the package's errors stand in its errors module, and each name ends in `Error`.
- 12: both classes are the ones of today.

## done criteria

`command_line/` defines its errors in `exceptions.py` and nowhere else.

## notes

`git add command_line/exceptions.py` before the gates that list tracked files. `server.py` takes only `tcp_host_port` from the client. Cards 432, 438, 439 and 440 rewrite the bodies that raise and catch the two.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One home and its old place, the importers by one command, one concept.
