# Sprint 120 — Finish `cli/install.py` and `cli/interpreter.py`

---
id: 120
status: pending
phase: 1
pass_kind: architecture
---

## scope

Finish `src/substrate/cli/install.py` and `src/substrate/cli/interpreter.py`: each opens with one plain sentence, and `install.py` imports `sysconfig` at the top. Verifiable property: both modules pass the structure test and the form lint.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `src/substrate/cli/install.py`
- `src/substrate/cli/interpreter.py`

## signal contract

### Emits

none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The docstring of the command function does not change: click prints it as help.

## artifact contract

### Files created

none

### Files modified

- `src/substrate/cli/install.py`
- `src/substrate/cli/interpreter.py`

### Steps

**1.** `src/substrate/cli/install.py`, lines 3–9, old:

```python
"""`substrate install` (K343)."""

from __future__ import annotations

import os
import sys
from pathlib import Path
```

new:

```python
"""Defines `substrate install`, which links the command into ~/.local/bin and adds that to PATH."""

from __future__ import annotations

import os
import sys
import sysconfig
from pathlib import Path
```

**2.** `src/substrate/cli/install.py`, lines 18–21, old:

```python
def _installed_script() -> Path | None:
    import sysconfig

    folders = [sysconfig.get_path("scripts")]
```

new:

```python
def _installed_script() -> Path | None:
    folders = [sysconfig.get_path("scripts")]
```

**3.** `src/substrate/cli/interpreter.py`, lines 3–13, old:

```python
"""The app's own Python interpreter and the processes it starts ().

The packaged app starts its server with `PYTHONHOME` set, because the bundled `python3` is a link
into the bundle and cannot find its standard library without it (`electron/main.js`, F10). Every
process the server starts inherited the variable: a session's `bash`, a run's checks, a CLI driver's
own shell. There a user's `python3` (any other interpreter) read the bundle's 3.14 library and died
with "Failed to import encodings module". The server calls `release_python_home` first thing: the
running interpreter has already found its home, and the processes it starts get the user's
environment. A process that runs the app's own interpreter takes its home back with
`own_interpreter_env`. Outside the packaged app `PYTHONHOME` is unset and both do nothing.
"""
```

new:

```python
"""Moves PYTHONHOME aside for child processes and restores it for the app's own interpreter."""
```

### Content assertions

- `grep -qx 'import sysconfig' src/substrate/cli/install.py`
- `sh -c '! grep -n "^    import " src/substrate/cli/install.py'`
- `grep -q '^"""Moves PYTHONHOME aside' src/substrate/cli/interpreter.py`

### Command exit codes

Each returns 0. `RUN` stands for `uv run --locked --extra dev --python 3.12`.

- `RUN ruff check src/substrate/cli/install.py src/substrate/cli/interpreter.py`
- `RUN ruff format --check src/substrate/cli/install.py src/substrate/cli/interpreter.py`
- `RUN ruff check --config ruff-form.toml src/substrate/cli/install.py src/substrate/cli/interpreter.py`
- `RUN mypy src/substrate/cli/install.py src/substrate/cli/interpreter.py`
- `RUN pytest tests/test_structure.py --runxfail -k "cli/install.py or cli/interpreter.py"`
- `RUN pytest tests/command_line/test_main_module.py tests/command_line/test_python_home.py tests/agents/patterns/test_coding_gate_python_home.py`

## done criteria

Both modules meet the form.

## notes

none

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] `Emits` names no tag; the card is behavior-preserving.
- [x] Assertions and commands run as written.
- [x] Observation contract not required (`architecture`).
- [x] Two files, one concept.
