# Sprint 121 — Finish the `resume` command

---
id: 121
status: pending
phase: 1
pass_kind: architecture
---

## scope

Finish `src/substrate/cli/resume.py`: it opens with one plain sentence, imports its three errors from `substrate.exceptions` and its shared helpers from `cli/utils.py`, and takes `_resume_maybe_tailing`, which only it calls, from `cli/_common.py`. `_common.py` then defines nothing and only re-exports. Verifiable property: `resume.py` passes the structure test and the form lint, and no module of `src/substrate` imports `cli/_common.py`.

## prerequisites

- 004 (defines `BusLockedError` and `UnsupportedPlatformError` in `src/substrate/exceptions.py`)
- 031 (moves `RegistrationError` there)
- 101 (creates `cli/utils.py`)
- 102, 103, 104, 107 (move the other modules of `cli/` off `cli/_common.py`)
- 106 (leaves `cli/_common.py` as quoted here)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md` ("The target tree", "Errors")
- `src/substrate/cli/resume.py`
- `src/substrate/cli/_common.py`

## signal contract

### Emits

none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The docstring of the command function does not change: click prints it as help.
- The exit codes do not change.

## artifact contract

### Files created

none

### Files modified

- `src/substrate/cli/resume.py`
- `src/substrate/cli/_common.py`

### Steps

**1.** `src/substrate/cli/resume.py`, lines 3–31, old:

```python
"""`substrate resume`."""

from __future__ import annotations

import asyncio
import sys
from pathlib import Path

import click

from substrate._support.errors import BusLockedError, UnsupportedPlatformError
from substrate.runtime.execution import Runtime
from substrate.topology.registration import RegistrationError

from . import main
from ._common import (
    EXIT_CONFIG,
    EXIT_FAILED,
    EXIT_LOCKED,
    EXIT_OK,
    EXIT_PAUSED,
    EXIT_SIGINT,
    _err,
    _load_attr,
    _resume_maybe_tailing,
)


@main.command()
```

new:

```python
"""Defines `substrate resume`, which continues a paused run on its existing record."""

from __future__ import annotations

import asyncio
import sys
from pathlib import Path
from typing import Any

import click

from substrate.exceptions import BusLockedError, RegistrationError, UnsupportedPlatformError
from substrate.runtime.execution import Runtime

from . import main
from .utils import (
    EXIT_CONFIG,
    EXIT_FAILED,
    EXIT_LOCKED,
    EXIT_OK,
    EXIT_PAUSED,
    EXIT_SIGINT,
    _drive_maybe_tailing,
    _err,
    _load_attr,
)


async def _resume_maybe_tailing(
    rt: Any, topology: Any, resume_event: Any, record_root: Path, tail_live: bool, verbose: bool
) -> Any:
    return await _drive_maybe_tailing(
        rt.resume(topology, resume_event=resume_event), record_root, tail_live, verbose
    )


@main.command()
```

**2.** `src/substrate/cli/_common.py`, lines 3–10 as card 106 leaves it, old:

```python
"""Re-exports `substrate.cli.utils` by its old name and keeps the helpers of single commands."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from .utils import (
```

new:

```python
"""Re-exports `substrate.cli.utils` by its old name."""

from __future__ import annotations

from .utils import (
```

**3.** `src/substrate/cli/_common.py`, lines 16–18 as card 106 leaves it, old:

```python
    EXIT_SIGINT,
    _drive_maybe_tailing,
    _err,
```

new:

```python
    EXIT_SIGINT,
    _err,
```

**4.** `src/substrate/cli/_common.py`, lines 34–44 as card 106 leaves it, the end of the file, old:

```python
    "_producer_label",
    "_resume_maybe_tailing",
]


async def _resume_maybe_tailing(
    rt: Any, topology: Any, resume_event: Any, record_root: Path, tail_live: bool, verbose: bool
) -> Any:
    return await _drive_maybe_tailing(
        rt.resume(topology, resume_event=resume_event), record_root, tail_live, verbose
    )
```

new:

```python
    "_producer_label",
]
```

### Content assertions

- `grep -qxF 'from substrate.exceptions import BusLockedError, RegistrationError, UnsupportedPlatformError' src/substrate/cli/resume.py`
- `sh -c '! grep -nE "_support|topology.registration" src/substrate/cli/resume.py'`
- `sh -c '! grep -nE "def |_maybe_tailing" src/substrate/cli/_common.py'`
- `sh -c '! grep -rnE "from (\.|substrate\.cli\.)_common import" src/substrate --include=*.py'`

### Command exit codes

Each returns 0. `RUN` stands for `uv run --locked --extra dev --python 3.12`.

- `RUN ruff check src/substrate/cli/resume.py src/substrate/cli/_common.py`
- `RUN ruff format --check src/substrate/cli/resume.py src/substrate/cli/_common.py`
- `RUN ruff check --config ruff-form.toml src/substrate/cli/resume.py src/substrate/cli/_common.py`
- `RUN mypy src/substrate/cli/resume.py src/substrate/cli/_common.py`
- `RUN pytest tests/test_structure.py --runxfail -k "cli/resume.py"`
- `RUN pytest tests/command_line`

## done criteria

The command module meets the form and holds the helper only it calls; `cli/_common.py` is a pure re-export, ready to go.

## notes

- `cli/_common.py` stays for the tests that cards 252 and 353 move; card 459 removes it.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] `Emits` names no tag; the card is behavior-preserving.
- [x] Assertions and commands run as written.
- [x] Observation contract not required (`architecture`).
- [x] Two files, one concept.
