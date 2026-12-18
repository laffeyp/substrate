# Sprint 107 — Finish the `stats` and `tail` commands

---
id: 107
status: pending
phase: 1
pass_kind: architecture
---

## scope

Finish `src/substrate/cli/stats.py` and `src/substrate/cli/tail.py`: each opens with one plain sentence and imports its helpers from `cli/utils.py`; `tail.py` imports `RUN_FINALISED` from `substrate.event.kinds` and `json` at the top. Verifiable property: both modules pass the structure test and the form lint.

## prerequisites

- The core cards (001–060) that create `src/substrate/event/kinds.py`.
- 101

## context_files

- `../sdd-kit-3/AGENTS.md`
- `src/substrate/cli/stats.py`
- `src/substrate/cli/tail.py`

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

- `src/substrate/cli/stats.py`
- `src/substrate/cli/tail.py`

### Steps

**1.** `src/substrate/cli/stats.py`, line 3, old:

```python
"""`substrate stats`."""
```

new:

```python
"""Defines `substrate stats`, which prints the last records of a run's sidecar file."""
```

**2.** `src/substrate/cli/stats.py`, line 14, old:

```python
from ._common import (
```

new:

```python
from .utils import (
```

**3.** `src/substrate/cli/tail.py`, lines 3–17, old:

```python
"""`substrate tail` (F-CLI-5)."""

from __future__ import annotations

import sys
from typing import Any

import click

from substrate._support.kinds import RUN_FINALISED
from substrate.record.live import attach
from substrate.record.record_reader import read_record

from . import main
from ._common import (
```

new:

```python
"""Defines `substrate tail`, which prints a record's events, filtered, and can follow it live."""

from __future__ import annotations

import json
import sys
from typing import Any

import click

from substrate.event.kinds import RUN_FINALISED
from substrate.record.live import attach
from substrate.record.record_reader import read_record

from . import main
from .utils import (
```

**4.** `src/substrate/cli/tail.py`, lines 47–50, old:

```python
    """Stream events from a live or closed record (F-CLI-5). Filters compose with AND."""
    import json as _json

    kind_set = set(kinds.split(",")) if kinds else None
```

new:

```python
    """Stream events from a live or closed record (F-CLI-5). Filters compose with AND."""
    kind_set = set(kinds.split(",")) if kinds else None
```

**5.** `src/substrate/cli/tail.py`, line 71, old:

```python
            click.echo(_json.dumps(envelope, sort_keys=True, separators=(",", ":")))
```

new:

```python
            click.echo(json.dumps(envelope, sort_keys=True, separators=(",", ":")))
```

### Content assertions

- `grep -qx 'from substrate.event.kinds import RUN_FINALISED' src/substrate/cli/tail.py`
- `sh -c '! grep -nE "_common|_support|_json" src/substrate/cli/stats.py src/substrate/cli/tail.py'`

### Command exit codes

Each returns 0. `RUN` stands for `uv run --locked --extra dev --python 3.12`.

- `RUN ruff check src/substrate/cli/stats.py src/substrate/cli/tail.py`
- `RUN ruff format --check src/substrate/cli/stats.py src/substrate/cli/tail.py`
- `RUN ruff check --config ruff-form.toml src/substrate/cli/stats.py src/substrate/cli/tail.py`
- `RUN mypy src/substrate/cli/stats.py src/substrate/cli/tail.py`
- `RUN pytest tests/test_structure.py --runxfail -k "cli/stats.py or cli/tail.py"`
- `RUN pytest tests/command_line/test_command_line.py`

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
