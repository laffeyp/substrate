# Sprint 106 — Finish the `run` command

---
id: 106
status: pending
phase: 1
pass_kind: architecture
---

## scope

Finish `src/substrate/cli/run.py`: it opens with one plain sentence, imports its three errors from `substrate.exceptions` and its shared helpers from `cli/utils.py`, and takes `_failure_summary` and `_run_maybe_tailing`, which only it calls, from `cli/_common.py`. Verifiable property: `run.py` passes the structure test and the form lint, and each of the two helpers is defined in it alone.

## prerequisites

- 004 (defines `BusLockedError` and `UnsupportedPlatformError` in `src/substrate/exceptions.py`)
- 031 (moves `RegistrationError` there)
- 101 (creates `cli/utils.py`)
- 105 (leaves `cli/_common.py` as quoted here)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md` ("The target tree", "Errors")
- `src/substrate/cli/run.py`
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

- `src/substrate/cli/run.py`
- `src/substrate/cli/_common.py`

### Steps

**1.** `src/substrate/cli/run.py`, lines 3–33, old:

```python
"""`substrate run` (F-CLI-1)."""

from __future__ import annotations

import asyncio
import sys
import uuid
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
    _failure_summary,
    _load_attr,
    _run_maybe_tailing,
)


@main.command()
```

new:

```python
"""Defines `substrate run`, which runs a topology from a module and writes its run record."""

from __future__ import annotations

import asyncio
import sys
import uuid
from pathlib import Path
from typing import Any

import click

from substrate.exceptions import BusLockedError, RegistrationError, UnsupportedPlatformError
from substrate.record.record_reader import read_record
from substrate.runtime.execution import Runtime

from . import main
from .utils import (
    EXIT_CONFIG,
    EXIT_FAILED,
    EXIT_LOCKED,
    EXIT_OK,
    EXIT_PAUSED,
    EXIT_SIGINT,
    FAILURE_KINDS,
    _drive_maybe_tailing,
    _err,
    _load_attr,
)


def _failure_summary(root: Path) -> tuple[dict[str, int], int]:
    counts: dict[str, int] = {}
    for env in read_record(root):
        kind = str(env.get("kind", ""))
        if kind in FAILURE_KINDS:
            short = kind.removeprefix("substrate.")
            counts[short] = counts.get(short, 0) + 1
    return counts, sum(counts.values())


async def _run_maybe_tailing(
    rt: Any, topology: Any, record_root: Path, tail_live: bool, verbose: bool
) -> Any:
    return await _drive_maybe_tailing(rt.run(topology), record_root, tail_live, verbose)


@main.command()
```

**2.** `src/substrate/cli/_common.py`, lines 8–12 as card 105 leaves it, old:

```python
from typing import Any

from substrate.record.record_reader import read_record

from .utils import (
```

new:

```python
from typing import Any

from .utils import (
```

**3.** `src/substrate/cli/_common.py`, lines 18–20 as card 105 leaves it, old:

```python
    EXIT_SIGINT,
    FAILURE_KINDS,
    _drive_maybe_tailing,
```

new:

```python
    EXIT_SIGINT,
    _drive_maybe_tailing,
```

**4.** `src/substrate/cli/_common.py`, lines 34–60 as card 105 leaves it, old:

```python
    "_err",
    "_failure_summary",
    "_format_event_line",
    "_load_attr",
    "_producer_label",
    "_resume_maybe_tailing",
    "_run_maybe_tailing",
]


def _failure_summary(root: Path) -> tuple[dict[str, int], int]:
    counts: dict[str, int] = {}
    for env in read_record(root):
        kind = str(env.get("kind", ""))
        if kind in FAILURE_KINDS:
            short = kind.removeprefix("substrate.")
            counts[short] = counts.get(short, 0) + 1
    return counts, sum(counts.values())


async def _run_maybe_tailing(
    rt: Any, topology: Any, record_root: Path, tail_live: bool, verbose: bool
) -> Any:
    return await _drive_maybe_tailing(rt.run(topology), record_root, tail_live, verbose)


async def _resume_maybe_tailing(
```

new:

```python
    "_err",
    "_format_event_line",
    "_load_attr",
    "_producer_label",
    "_resume_maybe_tailing",
]


async def _resume_maybe_tailing(
```

### Content assertions

- `grep -qxF 'from substrate.exceptions import BusLockedError, RegistrationError, UnsupportedPlatformError' src/substrate/cli/run.py`
- `sh -c '! grep -nE "_common|_support|topology.registration" src/substrate/cli/run.py'`
- `sh -c '! grep -nE "_failure_summary|_run_maybe_tailing|FAILURE_KINDS" src/substrate/cli/_common.py'`

### Command exit codes

Each returns 0. `RUN` stands for `uv run --locked --extra dev --python 3.12`.

- `RUN ruff check src/substrate/cli/run.py src/substrate/cli/_common.py`
- `RUN ruff format --check src/substrate/cli/run.py src/substrate/cli/_common.py`
- `RUN ruff check --config ruff-form.toml src/substrate/cli/run.py src/substrate/cli/_common.py`
- `RUN mypy src/substrate/cli/run.py src/substrate/cli/_common.py`
- `RUN pytest tests/test_structure.py --runxfail -k "cli/run.py"`
- `RUN pytest tests/command_line tests/examples/test_examples_through_the_command_line.py`

## done criteria

The command module meets the form and holds the helpers only it calls.

## notes

none

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] `Emits` names no tag; the card is behavior-preserving.
- [x] Assertions and commands run as written.
- [x] Observation contract not required (`architecture`).
- [x] Two files, one concept.
