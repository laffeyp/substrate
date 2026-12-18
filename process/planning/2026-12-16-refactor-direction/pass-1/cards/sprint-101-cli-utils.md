# Sprint 101 — `cli/_common.py` becomes `cli/utils.py`

---
id: 101
status: pending
phase: 1
pass_kind: architecture
---

## scope

The helpers the command modules share move from `src/substrate/cli/_common.py` to `src/substrate/cli/utils.py`, which also takes `FAILURE_KINDS` from `_support/kinds.py`. `cli/_common.py` is reduced to a re-export, because three tests still import it. Verifiable property: `src/substrate/cli/utils.py` passes the structure test and the form lint, and every name `_common` gave its importers is the same object in `utils`.

## prerequisites

- The core cards (001–060) that create `src/substrate/event/kinds.py`.

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md` ("The target tree", "Placement of the rest of `_support/`")
- `src/substrate/cli/_common.py`
- `src/substrate/_support/kinds.py`, for `FAILURE_KINDS`

## signal contract

### Emits

none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No helper's body changes except where the steps below say so.
- `process/signals/` is not modified.

## artifact contract

### Files created

- `src/substrate/cli/utils.py` (by `git mv` from `src/substrate/cli/_common.py`)

### Files modified

- `src/substrate/cli/_common.py` (written again as a re-export)

### Steps

**1.** `git mv src/substrate/cli/_common.py src/substrate/cli/utils.py`. Steps 2 to 5 edit `src/substrate/cli/utils.py`; line numbers are those of `_common.py` before the move.

**2.** Lines 3–4, old:

```python
"""Helpers shared by the command modules: exit codes, the stderr console, `path.py:attribute`
loading, event-line formatting, and the tailing drivers."""
```

new:

```python
"""Holds what the commands share: exit codes, stderr output, module loading and event lines."""
```

**3.** Lines 8–20, old:

```python
import asyncio
import importlib.util
import sys
import uuid
from pathlib import Path
from typing import Any

import click
from rich.console import Console

from substrate._support.kinds import FAILURE_KINDS
from substrate.record.live import attach
from substrate.record.record_reader import read_record
```

new:

```python
import asyncio
import importlib.util
import sys
import uuid
from importlib.metadata import PackageNotFoundError
from importlib.metadata import version as _dist_version
from pathlib import Path
from typing import Any

import click
from rich.console import Console

from substrate.event.kinds import (
    INPUT_BUILD_FAILED,
    PREDICATE_QUARANTINED,
    PRODUCER_EMITTED_INVALID,
    PRODUCER_FAILED,
)
from substrate.record.live import attach
from substrate.record.record_reader import read_record
```

**4.** Line 54, old:

```python
_FAILURE_KINDS = FAILURE_KINDS
```

new:

```python
FAILURE_KINDS: frozenset[str] = frozenset(
    {PRODUCER_FAILED, INPUT_BUILD_FAILED, PREDICATE_QUARANTINED, PRODUCER_EMITTED_INVALID}
)
_FAILURE_KINDS = FAILURE_KINDS
```

**5.** Lines 136–140, old:

```python
def _resolve_version() -> str:
    from importlib.metadata import PackageNotFoundError
    from importlib.metadata import version as _dist_version

    try:
```

new:

```python
def _resolve_version() -> str:
    try:
```

**6.** Create `src/substrate/cli/_common.py` with exactly this content:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Re-exports the names of `substrate.cli.utils` under the module's old name."""

from __future__ import annotations

from .utils import (
    _FAILURE_KINDS,
    EXIT_CONFIG,
    EXIT_FAILED,
    EXIT_LOCKED,
    EXIT_OK,
    EXIT_PAUSED,
    EXIT_SIGINT,
    _err,
    _failure_summary,
    _format_event_line,
    _load_attr,
    _producer_label,
    _resolve_version,
    _resume_maybe_tailing,
    _run_maybe_tailing,
)

__all__ = [
    "EXIT_CONFIG",
    "EXIT_FAILED",
    "EXIT_LOCKED",
    "EXIT_OK",
    "EXIT_PAUSED",
    "EXIT_SIGINT",
    "_FAILURE_KINDS",
    "_err",
    "_failure_summary",
    "_format_event_line",
    "_load_attr",
    "_producer_label",
    "_resolve_version",
    "_resume_maybe_tailing",
    "_run_maybe_tailing",
]
```

### Content assertions

- `grep -q '^FAILURE_KINDS: frozenset\[str\] = frozenset($' src/substrate/cli/utils.py`
- `sh -c '! grep -n "_support" src/substrate/cli/utils.py src/substrate/cli/_common.py'`
- `sh -c '! grep -nE "^(async )?def |^class " src/substrate/cli/_common.py'`

### Command exit codes

Each returns 0. `RUN` stands for `uv run --locked --extra dev --python 3.12`.

- `RUN ruff check src/substrate/cli/utils.py src/substrate/cli/_common.py`
- `RUN ruff format --check src/substrate/cli/utils.py src/substrate/cli/_common.py`
- `RUN ruff check --config ruff-form.toml src/substrate/cli/utils.py src/substrate/cli/_common.py`
- `RUN mypy src/substrate/cli/utils.py src/substrate/cli/_common.py`
- `RUN pytest tests/test_structure.py --runxfail -k "cli/utils.py"`
- `RUN pytest tests/command_line`

## done criteria

`substrate.cli.utils` holds the commands' shared helpers, and `substrate.cli._common` only re-exports them.

## notes

- `cli/_common.py` is not run through the structure test: its name breaks rules 2 and 7 until it is removed. After cards 102 to 107 its only importers are `tests/command_line/test_command_line.py:14`, `tests/command_line/test_failure_surfacing.py:20` and `tests/examples/test_topology_pressure.py:22`, carded by other groups. The closing cards remove it.
- `_support/kinds.py` keeps its own `FAILURE_KINDS` until `_support/` is removed; nothing in the command line reads it after this card.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] `Emits` names no tag; the card is behavior-preserving.
- [x] Assertions and commands run as written.
- [x] Observation contract not required (`architecture`).
- [x] Two files, one concept.
