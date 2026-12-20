---
id: 431
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 431 — the command line lists its modules

*Committed in substrate-ui.*

## scope

`command_line/__init__.py`, which is empty, says in one sentence what the package is and lists its modules in `__all__`. It imports none of them.

## prerequisites

- 421 (creates `command_line/exceptions.py`)

## context_files

- `../standards/python-form.md`, rule 5
- `../sdd-kit-3/AGENTS.md`
- `command_line/__main__.py`
- `server.py`, the import of `daemon_client`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `import command_line` loads no module of the package.
- `from command_line import daemon_client` gives the module, as today.

## artifact contract

### Files created

- none

### Files modified

- `command_line/__init__.py`
- `WORKING_AGREEMENT.md`, one row

### Edits

**`command_line/__init__.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The program's verbs for a person at a terminal, and the modules the verbs share."""

__all__ = [
    "builder",
    "bundle",
    "chat",
    "chat_stream",
    "configuration",
    "console",
    "daemon",
    "daemon_client",
    "exceptions",
    "handoff",
    "language",
    "session",
]
```

**`WORKING_AGREEMENT.md`**, the row that begins `| The program's command line: which verbs it has |`. Old:

```
`handoff`, `language`, `session`; writes no state. `command_line/` is a root package
```

New:

```
`handoff`, `language`, `session`; writes no state. `command_line/__init__.py` lists the modules and imports none, so the server's one import loads its client alone. `command_line/` is a root package
```

### Content assertions

- The face lists every module but the command itself:

```
uv run --project . python -c '
from pathlib import Path
import command_line
modules = {path.stem for path in Path("command_line").glob("*.py")} - {"__init__", "__main__"}
assert set(command_line.__all__) == modules, modules ^ set(command_line.__all__)
'
```

- It loads none of them, and the client loads no verb:

```
uv run --project . python -c '
import sys
import command_line
assert not [name for name in sys.modules if name.startswith("command_line.")]
from command_line import daemon_client
assert {name for name in sys.modules if name.startswith("command_line.")} == {"command_line.daemon_client", "command_line.exceptions"}
'
```

### Command exit codes

- `uv run --project . ruff check command_line` returns 0
- `uv run --project . ruff format --check command_line` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select D104,D400,INP001 command_line` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check command_line/__init__.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python -m pytest tests/orchestration/command_line/test_verbs_listed.py tests/test_server_composition_111.py tests/orchestration/test_modules_import_alone.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. `test_verbs_listed.py` runs `python -m command_line --help` as a process.

## rules

- 5: no `__init__.py` is empty, and this one is a collection: its names are its modules. Five verbs, `builder`, `chat`, `daemon`, `handoff` and `language`, are functions that bear the name of their module, which a face may not export, so each stays at its module path.

## done criteria

The face of `command_line/` states what the package holds.

## notes

`server.py` imports the client for its default host and port. A face that imported the verbs would load `click`, `rich`, the replay and the catalog into the server.

The writer typed a package of two modules with such a face: ruff, mypy and vulture take it.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
