---
id: 433
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 433 — the defaults of a chat have a type

*Committed in substrate-ui.*

## scope

`configuration.defaults()` gives a `Defaults` with the two fields a verb reads, `driver` and `workspace`, where it gave a dict of five. One function reads a section of `config.toml`, and the imports stand at the top.

## prerequisites

- 405 (changes `command_line/configuration.py`)
- 421 (changes `command_line/chat.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `command_line/configuration.py`
- `command_line/chat.py`, the function `chat`
- `tests/orchestration/command_line/test_chat.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- A missing file, a missing section and a section that is no table read as empty. A malformed file prints its line and reads as empty.
- The defaults are `deterministic` and `.`.
- `config_path_default` keeps its name: two modules call it, and a test replaces it.

## artifact contract

### Files created

- none

### Files modified

- `command_line/configuration.py`
- `command_line/chat.py`, two lines
- `WORKING_AGREEMENT.md`, one row

### Edits

**`command_line/configuration.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The command line's configuration file, `config.toml` in the state folder, and its sections."""

from __future__ import annotations

import tomllib
from pathlib import Path
from typing import Any

from msgspec import Struct

from command_line.console import console
from substrate import substrate_home


class Defaults(Struct, frozen=True):
    driver: str
    workspace: str


def config_path_default() -> Path:
    return substrate_home() / "config.toml"


def load_config() -> dict[str, Any]:
    path = config_path_default()
    if not path.exists():
        return {}
    with path.open("rb") as file:
        try:
            return tomllib.load(file)
        except tomllib.TOMLDecodeError as error:
            console.print(f"[config] {path}: {type(error).__name__}: {error}; using defaults")
            return {}


def _section(name: str) -> dict[str, Any]:
    section = load_config().get(name, {})
    return section if isinstance(section, dict) else {}


def defaults() -> Defaults:
    section = _section("defaults")
    return Defaults(
        driver=str(section.get("driver", "deterministic")),
        workspace=str(section.get("workspace", ".")),
    )


def daemon_server_path() -> str | None:
    path = _section("daemon").get("server_path")
    return path if isinstance(path, str) and path else None
```

**`command_line/chat.py`**, in `chat`. Old:

```python
    driver = driver or defaults["driver"]
    workspace_val = workspace or defaults["workspace"]
```

New:

```python
    driver = driver or defaults.driver
    workspace_val = workspace or defaults.workspace
```

**`WORKING_AGREEMENT.md`**, the row of the command line's configuration. Old:

```
(`config_path_default`, `load_config`, `defaults`, `daemon_server_path`)
```

New:

```
(`config_path_default`, `load_config`, `Defaults`, `defaults`, `daemon_server_path`)
```

### Content assertions

- The four ways a file can be read:

```
uv run --project . python -c '
import os, tempfile
from pathlib import Path
home = Path(tempfile.mkdtemp())
os.environ["SUBSTRATE_HOME"] = str(home)
from command_line import configuration as c
read = lambda: (c.defaults().driver, c.defaults().workspace, c.daemon_server_path())
assert read() == ("deterministic", ".", None)
(home / "config.toml").write_text("defaults = 1\n[daemon]\nserver_path = 3\n")
assert read() == ("deterministic", ".", None)
(home / "config.toml").write_text("[defaults]\ndriver = \"claude\"\nrole = \"x\"\n[daemon]\nserver_path = \"/a.py\"\n")
assert read() == ("claude", ".", "/a.py")
(home / "config.toml").write_text("not [ toml")
assert read() == ("deterministic", ".", None)
'
```

### Command exit codes

- `uv run --project . ruff check command_line` returns 0
- `uv run --project . ruff format --check command_line` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115 command_line/configuration.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check command_line/configuration.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/command_line/test_chat.py tests/orchestration/command_line/test_chat_signals.py tests/orchestration/test_modules_import_alone.py -q -p no:cacheprovider` returns 0

## observation contract

`test_chat.py` runs `chat` with a file that names a driver and a folder, and reads what reaches the daemon's client.

## rules

- 11: `role`, `bundle` and `isolate` were read and given to nobody, and the parameter of `load_config` had no caller. A file that names them still loads.
- 12: the two readers of a section share the one that finds it.
- 16: known fields make a class, and a Struct is the form of data that is read from a file.
- 19: the `try` holds the one call that can fail.

## done criteria

`configuration.py` gives a typed `Defaults`.

## notes

No option of `chat` goes: it has none for a role, a bundle or an isolated folder, so a key of that name never changed a session.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept.
