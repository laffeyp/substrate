---
id: 146
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 146 — the result of a run is in `topology/run_result.py`

## scope

`topology/run_result.py` is created and holds `RunResult`, the context variable `CURRENT_RUNTIME` and `current_record_root`, moved from `runtime/run_result.py`. The old module gives them from there, and `RunPhase` and `RunStatus` from `bus/phase.py`, so each is defined once. `current_record_root` reads the Runtime's public `record_root`.

## prerequisites

- 126 (creates `bus/phase.py`)
- 134 (gives the `Runtime` its `record_root`)
- 136 (leaves one `Runtime`)
- 137, 139 (leave nothing in `bus/` that imports `runtime/`)
- 160 (changes `runtime/run_result.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/PLAN-2026-12-16-refactor-direction-r4.md`, pass 3, "The rest of `runtime/`"
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, the target tree
- `src/substrate/runtime/run_result.py`
- `src/substrate/topology/runtime.py`
- `src/substrate/bus/phase.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `from substrate.runtime.run_result import CURRENT_RUNTIME, RunPhase, RunResult, RunStatus, current_record_root` keeps working.
- There is one `CURRENT_RUNTIME`.

## artifact contract

### Files created

- `src/substrate/topology/run_result.py`

### Files modified

- `src/substrate/runtime/run_result.py`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, one line of the tree

### Edits

**`src/substrate/topology/run_result.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""A run's result, and the reads of the run that the calling code is in."""

from __future__ import annotations

import contextvars
from pathlib import Path
from typing import TYPE_CHECKING, Any

from msgspec import Struct

from ..bus.phase import RunStatus
from ..event import Event

if TYPE_CHECKING:
    from .runtime import Runtime


class RunResult(Struct, frozen=True):
    run_id: str
    record_root: str
    status: RunStatus
    final_event: Event | None
    elapsed_seconds: float
    finalisation_payload: Any | None


CURRENT_RUNTIME: contextvars.ContextVar[Runtime | None] = contextvars.ContextVar(
    "substrate.CURRENT_RUNTIME", default=None
)


def current_record_root() -> Path | None:
    runtime = CURRENT_RUNTIME.get()
    return runtime.record_root if runtime is not None else None
```

**`src/substrate/runtime/run_result.py`**, from line 3 to the end of the file. Old: every line from

```python
"""A run's status, phase and result, and the ambient reads of the run a coroutine is in."""
```

to the last line,

```python
    return runtime._record_root if runtime is not None else None
```

New:

```python
"""The old path of `topology/run_result.py` and `bus/phase.py`, deprecated."""

from ..bus.phase import RunPhase, RunStatus
from ..topology.run_result import CURRENT_RUNTIME, RunResult, current_record_root

__all__ = ["CURRENT_RUNTIME", "RunPhase", "RunResult", "RunStatus", "current_record_root"]
```

**`process/planning/2026-12-16-refactor-direction/FORM-substrate.md`**, in the target tree, as card 134 leaves it. Old:

```
    run_start.py
    runtime.py
```

New:

```
    run_result.py
    run_start.py
    runtime.py
```

### Content assertions

- `uv run --locked --extra dev --python 3.12 python -c "from substrate.bus import phase; from substrate.runtime import run_result as old; from substrate.topology import run_result as new; raise SystemExit(old.RunStatus is not phase.RunStatus or old.CURRENT_RUNTIME is not new.CURRENT_RUNTIME)"`
- `sh -c 'for module in substrate.runtime.run_result substrate.topology.run_result substrate.bus.phase substrate.runtime.execution substrate.record.projections.graph substrate.topology; do uv run --locked --extra dev --python 3.12 python -c "import $module" || exit 1; done'`
- `uv run --locked --extra dev --python 3.12 ruff check --select SLF001,FBT001 src/substrate/runtime src/substrate/topology src/substrate/bus`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/topology/run_result.py src/substrate/runtime/run_result.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/topology/run_result.py src/substrate/runtime/run_result.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/runtime tests/topology tests/producer tests/record/projections tests/topologies/tool_loop tests/test_structure.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 11: what a run gives back is beside the machinery that runs it.
- 15: `current_record_root` uses the Runtime's property, not its private field.
- 16: the status and the phase of a run have one definition again.

## done criteria

Each name of the old module is defined once, outside `runtime/`.

## notes

The second assertion begins an import at each module where a cycle could close. `topology/run_result.py` imports only `bus/` and `event/`, and neither imports `topology/`.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files and one line of the form, one concept.
