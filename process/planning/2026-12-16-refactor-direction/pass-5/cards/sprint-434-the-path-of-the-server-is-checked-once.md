---
id: 434
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 434 — the path of the server is checked once

*Committed in substrate-ui.*

## scope

In `command_line/daemon.py` one function gives the path of `server.py` or ends the command, where two functions each checked it. `builder.py` catches the one error that reading the port can raise, and gets the test it never had, which passes before the change and after it. Both modules import at the top.

## prerequisites

- 405 (changes `command_line/builder.py`)
- 432, 433 (rewrite the two modules these call)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `command_line/daemon.py`, `command_line/builder.py`
- `command_line/daemon_client.py`, as card 432 leaves it
- `command_line/configuration.py`, as card 433 leaves it
- `tests/orchestration/command_line/test_chat.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Each verb keeps its help, its options, its printed texts and its exit codes, the two different lines for a missing `server_path` among them.
- The daemon is started by the same two forks, and the wait is thirty tries a tenth of a second apart.

## artifact contract

### Files created

- `tests/orchestration/command_line/test_builder.py`

### Files modified

- `command_line/daemon.py`
- `command_line/builder.py`

### Edits

1. **`tests/orchestration/command_line/test_builder.py`**, the whole file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The `builder` verb opens the studio page of the state folder, or says where to find it."""

from __future__ import annotations

import os
from pathlib import Path

import pytest
from click.testing import CliRunner

from command_line.__main__ import main
from command_line.console import console


@pytest.fixture
def state_folder(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    monkeypatch.setenv("SUBSTRATE_HOME", str(tmp_path))
    console.width = 1000
    console.height = 40
    return tmp_path


@pytest.fixture
def opened(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    log = tmp_path / "opened.txt"
    programs = tmp_path / "programs"
    programs.mkdir()
    for name in ("open", "xdg-open"):
        program = programs / name
        program.write_text(f'#!/bin/sh\necho "$@" >> "{log}"\n', encoding="utf-8")
        program.chmod(0o755)
    monkeypatch.setenv("PATH", f"{programs}{os.pathsep}{os.environ['PATH']}")
    return log


def test_the_studio_page_of_the_state_folder_is_opened(state_folder: Path, opened: Path) -> None:
    studio = state_folder / "studio.html"
    studio.write_text("<html></html>", encoding="utf-8")

    result = CliRunner().invoke(main, ["builder"])

    assert (result.exit_code, result.output) == (0, f"[builder] opened {studio}\n")
    assert opened.read_text(encoding="utf-8") == f"{studio}\n"


@pytest.mark.parametrize(
    ("port", "advice"),
    [
        (
            "8123",
            "if the daemon is running, open http://127.0.0.1:8123/studio.html in your browser",
        ),
        ("none", "start the daemon and open /studio.html"),
    ],
    ids=["address", "no-number"],
)
def test_without_the_page_the_verb_says_where_to_find_it(
    state_folder: Path, opened: Path, monkeypatch: pytest.MonkeyPatch, port: str, advice: str
) -> None:
    monkeypatch.setenv("SUBSTRATE_DAEMON_HOST", "127.0.0.1")
    monkeypatch.setenv("SUBSTRATE_DAEMON_PORT", port)

    result = CliRunner().invoke(main, ["builder"])

    studio = state_folder / "studio.html"
    assert (result.exit_code, result.output) == (0, f"[builder] no {studio} on disk; {advice}\n")
    assert not opened.exists()
```

2. Before either module changes, the test passes on the code as it stands. The command returns 0, or the card stops here:

```
git diff --quiet HEAD -- command_line && uv run --project . python -m pytest tests/orchestration/command_line/test_builder.py -q -p no:cacheprovider
git add tests/orchestration/command_line/test_builder.py
```

3. **`command_line/daemon.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The `daemon` verb and the daemon's launch from the command line."""

from __future__ import annotations

import os
import sys
import time
from pathlib import Path

import click

from command_line import configuration, daemon_client
from command_line.console import EXIT_CONFIG, console

LAUNCH_TRIES = 30
LAUNCH_PAUSE_SECONDS = 0.1


def _become_server(server_path: str) -> None:
    os.execv(sys.executable, [sys.executable, server_path])  # noqa: S606 — the daemon replaces this process


def _double_fork_daemon(server_path: str) -> None:
    child = os.fork()
    if child != 0:
        os.waitpid(child, 0)
        return
    os.setsid()
    if os.fork() != 0:
        os._exit(0)
    null = os.open(os.devnull, os.O_RDWR)
    for stream in (0, 1, 2):
        os.dup2(null, stream)
    _become_server(server_path)


def _server_path(when_unset: str) -> str:
    server_path = configuration.daemon_server_path()
    if server_path is None:
        console.print(when_unset)
        raise SystemExit(EXIT_CONFIG)
    if not Path(server_path).exists():
        console.print(f"[config] [daemon] server_path {server_path!r} does not exist")
        raise SystemExit(EXIT_CONFIG)
    return server_path


def _answers_in_time() -> bool:
    for _ in range(LAUNCH_TRIES):
        if daemon_client.is_running(timeout=0.5):
            return True
        time.sleep(LAUNCH_PAUSE_SECONDS)
    return False


def ensure_daemon_running() -> None:
    if daemon_client.is_running(timeout=1.0):
        return
    server_path = _server_path(
        "[config] daemon not running and [daemon] server_path is empty in "
        f"{configuration.config_path_default()} — set it to the absolute path of "
        "substrate-ui/server.py, or start the daemon manually."
    )
    _double_fork_daemon(server_path)
    if not _answers_in_time():
        console.print(
            "[config] daemon failed to start; try `python -m command_line daemon --foreground`"
        )
        raise SystemExit(EXIT_CONFIG)


@click.command(
    "daemon",
    help="Start the substrate daemon. Reads `[daemon] server_path` from "
    "`~/.substrate/config.toml` for the executable path. `--foreground` "
    "execs into the daemon process; without it, the CLI double-forks and "
    "exits after the child is up.",
)
@click.option("--foreground", is_flag=True, help="run the daemon in the foreground (blocks)")
def daemon(*, foreground: bool) -> None:
    server_path = _server_path(
        f"[config] [daemon] server_path not set in {configuration.config_path_default()}; "
        "set it to the absolute path of substrate-ui/server.py"
    )
    if foreground:
        _become_server(server_path)
    _double_fork_daemon(server_path)
    console.print(f"[daemon] launched {server_path}")
```

4. **`command_line/builder.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The `builder` verb."""

from __future__ import annotations

import subprocess
import sys

import click

from command_line import daemon_client
from command_line.console import console
from substrate import substrate_home


@click.command(
    "builder",
    help="Open the substrate studio in the default browser.\n\n"
    "Looks for `~/.substrate/studio.html` first; if absent, prints the URL "
    "the running daemon serves at `/studio.html` (piece G ships the file).",
)
def builder() -> None:
    studio = substrate_home() / "studio.html"
    if studio.exists():
        opener = "open" if sys.platform == "darwin" else "xdg-open"
        subprocess.run([opener, str(studio)], check=False)
        console.print(f"[builder] opened {studio}")
        return
    try:
        host, port = daemon_client.tcp_host_port()
    except ValueError:
        console.print(f"[builder] no {studio} on disk; start the daemon and open /studio.html")
        return
    console.print(
        f"[builder] no {studio} on disk; if the daemon is running, "
        f"open http://{host}:{port}/studio.html in your browser"
    )
```

### Content assertions

- `sh -c '! grep -nE "^ +(import|from) |except Exception" command_line/daemon.py command_line/builder.py'`

### Command exit codes

- `uv run --project . ruff check command_line tests/orchestration/command_line` returns 0
- `uv run --project . ruff format --check command_line tests/orchestration/command_line` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,ANN401,PT011 tests/orchestration/command_line/test_builder.py` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115 command_line/daemon.py command_line/builder.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check command_line/daemon.py command_line/builder.py tests/orchestration/command_line/test_builder.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_private_imports.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/command_line/test_builder.py tests/orchestration/command_line/test_chat.py tests/orchestration/command_line/test_verbs_listed.py tests/orchestration/test_modules_import_alone.py -q -p no:cacheprovider` returns 0

## observation contract

`test_builder.py` runs `builder` with a page in the state folder, with none, and with a port that is no number. It reads the whole line the verb prints and what the program that opens a page was given.

The `daemon` verb starts a real daemon and the next call finds it. The server is a small one, so that nothing of the user's state is touched:

```
sh -c '
home=$(mktemp -d)
port=$(python3 -c "import socket; s = socket.socket(); s.bind((\"127.0.0.1\", 0)); print(s.getsockname()[1])")
printf "from http.server import HTTPServer, BaseHTTPRequestHandler\nHTTPServer((\"127.0.0.1\", %s), BaseHTTPRequestHandler).handle_request()\n" "$port" > "$home/server.py"
printf "[daemon]\nserver_path = \"%s\"\n" "$home/server.py" > "$home/config.toml"
SUBSTRATE_HOME="$home" SUBSTRATE_DAEMON_SOCK=/nonexistent/socket SUBSTRATE_DAEMON_PORT="$port" uv run --project . python -c "from command_line.daemon import ensure_daemon_running; ensure_daemon_running()"
'
```

It returns 0. The small server answers one connection, the one that finds it, and ends.

## rules

- 12: the path is checked in one place, and each caller brings the words for a path that is not set.
- 14: `--foreground` is an option of the verb, given by name.
- 19: reading the port raises `ValueError` and nothing else, so that is what is caught. The verb no longer hides another fault.
- 21: the test runs the verb as a person does. It replaces `open` and `xdg-open`, which are the outside world, by a program of the same name on the path, and nothing of the app.

## done criteria

Neither module imports inside a function, `server_path` is checked in one, and `builder` has a test that passed on the old code too.

## notes

`scripts/baselines/private_imports.json` holds `command_line/daemon.py` with 1, for `os._exit`. The line is still there, and the count stays.

The writer ran the test against `command_line/` at `c8944615`, from the scratch folder: three passed. Rich copies the terminal size when `console` is built, at import, so a fixture `COLUMNS` does not change it. The test sets `console.width` and `console.height` so a long path stays one line. E5, 2026-12-20: the first stop was the three tests wrapping under CliRunner at 80 columns.

Card 948 takes the file to `tests/command_line/` with its folder.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two modules, and the test of one that had none; one concept: how the command line finds the server.
