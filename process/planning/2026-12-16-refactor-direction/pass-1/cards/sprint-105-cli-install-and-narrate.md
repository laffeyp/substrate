# Sprint 105 — Finish the `install` and `narrate` commands

---
id: 105
status: pending
phase: 1
pass_kind: architecture
---

## scope

Finish `src/substrate/cli/install.py` and `src/substrate/cli/narrate.py`: each opens with one plain sentence, `install.py` imports `sysconfig` at the top, and `narrate.py` imports its helpers from `cli/utils.py`. Verifiable property: both modules pass the structure test and the form lint.

## prerequisites

- 101

## context_files

- `../sdd-kit-3/AGENTS.md`
- `src/substrate/cli/install.py`
- `src/substrate/cli/narrate.py`

## signal contract

### Emits

none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The docstrings of the command functions do not change: click prints them as help.

## artifact contract

### Files created

none

### Files modified

- `src/substrate/cli/install.py`
- `src/substrate/cli/narrate.py`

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

**3.** `src/substrate/cli/narrate.py`, line 3, old:

```python
"""`substrate narrate`."""
```

new:

```python
"""Defines `substrate narrate`, which tells a run record as prose or prints its summary."""
```

**4.** `src/substrate/cli/narrate.py`, line 13, old:

```python
from ._common import (
```

new:

```python
from .utils import (
```

### Content assertions

- `grep -qx 'import sysconfig' src/substrate/cli/install.py`
- `sh -c '! grep -n "^    import " src/substrate/cli/install.py'`
- `sh -c '! grep -n "_common" src/substrate/cli/narrate.py'`

### Command exit codes

Each returns 0. `RUN` stands for `uv run --locked --extra dev --python 3.12`.

- `RUN ruff check src/substrate/cli/install.py src/substrate/cli/narrate.py`
- `RUN ruff format --check src/substrate/cli/install.py src/substrate/cli/narrate.py`
- `RUN ruff check --config ruff-form.toml src/substrate/cli/install.py src/substrate/cli/narrate.py`
- `RUN mypy src/substrate/cli/install.py src/substrate/cli/narrate.py`
- `RUN pytest tests/test_structure.py --runxfail -k "cli/install.py or cli/narrate.py"`
- `RUN pytest tests/command_line/test_main_module.py tests/command_line/test_command_line.py`

## done criteria

Both command modules meet the form.

## notes

none

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] `Emits` names no tag; the card is behavior-preserving.
- [x] Assertions and commands run as written.
- [x] Observation contract not required (`architecture`).
- [x] Two files, one concept.
