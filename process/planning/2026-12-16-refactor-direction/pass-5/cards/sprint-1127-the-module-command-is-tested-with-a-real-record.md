---
id: 1127
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 1127 — the module command is tested with a real record

## scope

Finish `tests/substrate_command_line/test_main_module.py` with corrected 134's real `python -m substrate replay` test. Remove the combined install test only after 1126 has added all its assertions as public-interface tests. The subprocess keeps its 120-second limit.

## prerequisites

- 113, which moves the file.
- 1126, which supplies the three install tests before the combined test is removed.

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/substrate_command_line/test_main_module.py`, unchanged since 113
- `tests/substrate_command_line/test_install.py`, as 1126 leaves it
- `src/substrate/__main__.py`
- `src/substrate_command_line/__init__.py`
- `src/substrate/topology/topology.py`, `Initial`, `Topology.run`
- `src/substrate/producer/producer.py`, `Producer`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- The files under `context_files`.

### Invariants

- The real subprocess still must exit 0 and print `replay successful` within 120 seconds.
- All install assertions remain in the tests added by 1126; its original three tests remain unchanged.
- No production source, run record or application behavior changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/substrate_command_line/test_main_module.py`

### Edits

Replace the whole file. The exact old file at `0eab1695`, unchanged by 1126, is:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests `python -m substrate` and the `substrate install` command that puts `substrate` on PATH."""

from __future__ import annotations

import asyncio
import subprocess
import sys
from pathlib import Path

import pytest
from msgspec import Struct

from substrate.producer.definition import Producer
from substrate.runtime.execution import Runtime
from substrate.topology.definition import Initial, Topology
from substrate.termination.policy import quiescence


class _Tick(Struct, frozen=True):
    n: int


async def _ticker(inp):
    yield _Tick(n=1)


_ticker_producer = Producer(_ticker, (_Tick,))
_TOPOLOGY = Topology(
    producers=(_ticker_producer,),
    initial=(Initial(_ticker_producer, input=None),),
    termination=quiescence(),
)


def test_python_m_substrate_runs_the_cli(tmp_path: Path) -> None:
    root = tmp_path / "record"
    asyncio.run(Runtime(root).run(_TOPOLOGY))
    out = subprocess.run(
        [sys.executable, "-m", "substrate", "replay", str(root)],
        capture_output=True,
        text=True,
        timeout=120,
    )
    assert out.returncode == 0, out.stderr[-2000:]
    assert "replay successful" in out.stdout


def test_substrate_install_links_the_command_and_adds_it_to_path_once(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from click.testing import CliRunner

    import substrate_command_line as cli

    script = tmp_path / "scripts" / "substrate"
    script.parent.mkdir()
    script.write_text("#!/bin/sh\n")
    home = tmp_path / "home"
    home.mkdir()
    monkeypatch.setattr("substrate_command_line.install._installed_script", lambda: script)
    monkeypatch.setenv("HOME", str(home))
    monkeypatch.setenv("SHELL", "/bin/zsh")
    monkeypatch.setenv("PATH", "/usr/bin:/bin")
    for _ in range(2):
        result = CliRunner().invoke(cli.main, ["install"])
        assert result.exit_code == 0, result.output
    link = home / ".local" / "bin" / "substrate"
    assert link.is_symlink() and link.resolve() == script.resolve()
    for profile in (".zshrc", ".zprofile"):
        assert (home / profile).read_text().count("substrate install") == 1
    assert "open a new terminal" in result.output

    other = tmp_path / "home2"
    other.mkdir()
    monkeypatch.setenv("HOME", str(other))
    monkeypatch.setenv("PATH", f"{other / '.local' / 'bin'}:/usr/bin")
    result = CliRunner().invoke(cli.main, ["install"])
    assert result.exit_code == 0 and "substrate is ready" in result.output
    assert not (other / ".zshrc").exists()
```

New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that `python -m substrate` is the command `substrate`."""

import asyncio
import subprocess
import sys
from pathlib import Path

from msgspec import Struct

from substrate.producer.producer import Producer
from substrate.topology.topology import Initial, Topology


class Note(Struct, frozen=True):
    text: str


async def write(topic):
    yield Note(text=topic)


_WRITER = Producer(write, (Note,))
_ESSAY = Topology(producers=(_WRITER,), initial=(Initial(_WRITER, "tides"),))


def test_python_m_substrate_runs_a_verb(tmp_path: Path) -> None:
    asyncio.run(_ESSAY.run(tmp_path))

    finished = subprocess.run(
        [sys.executable, "-m", "substrate", "replay", str(tmp_path)],
        capture_output=True,
        text=True,
        timeout=120,
        check=False,
    )

    assert finished.returncode == 0, finished.stderr
    assert "replay successful" in finished.stdout
```

### Content assertions

- `sh -c '! git grep -nP "(?<![A-Za-z0-9_])_installed_script(?![A-Za-z0-9_])" -- tests'` returns 0.

This checks the private identifier or reference, including its string form, without matching the longer test name `test_the_command_is_linked_to_the_installed_script`. It ran against the original source at `0eab1695` and exited 1, printing the private monkeypatch at `test_main_module.py:62` (C11a).

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/substrate_command_line/test_main_module.py` returns 0.
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,E722,BLE001,S110,B904,PT011 tests/substrate_command_line/test_main_module.py` returns 0.
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/substrate_command_line/test_main_module.py` returns 0.
- `uv run --locked --extra dev --python 3.12 pytest tests/substrate_command_line/test_main_module.py tests/substrate_command_line/test_install.py` returns 0.
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py` returns 0.

## observation contract

The scoped test creates a real record and starts the real module command in a subprocess. Its exit code and output are the observation. No app operation is required.

## rules

Rules 11–21: `Note` is the existing msgspec event representation; `write` yields that event; the test checks one public command behavior. Reuse `Producer`, `Initial`, `Topology.run`, `asyncio.run`, `subprocess.run`, `sys.executable` and pytest's temporary path. No project piece is replaced. The synchronous test runs the topology through `asyncio.run`, then starts the owned, bounded subprocess outside the event loop. All imports are at the top.

## done criteria

The real module command test passes and no test references the private install identifier. All install behavior remains covered by 1126.

## notes

Review correction, 2026-12-20: the test remains synchronous and uses the original `asyncio.run` pattern for record creation. Its blocking `subprocess.run` therefore runs outside the event loop, as rule 20 requires. The real command, timeout and assertions are unchanged.

This is the second half of the authorized E5 recut of 134. The combined install test is split, not discarded: symlink type and target, both successful installs, both zsh profiles' single marker, the second new-terminal message, existing-PATH success and ready message, and absent `.zshrc` are in 1126. All three original install tests stay. No full-suite expansion is added.

Commit only the changed test file through the normal hook: `git -c core.hooksPath=.githooks commit -m "pass 5, card 1127: the module command is tested with a real record"`. Never skip the hook.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] Context names the source and existing parts used.
- [x] Emits names no new signal.
- [x] Assertions and commands are runnable and require exit 0.
- [x] The tests supply the observation contract.
- [x] One file, one concept.
