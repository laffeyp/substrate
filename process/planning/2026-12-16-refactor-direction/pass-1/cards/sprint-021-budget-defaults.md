# Sprint 021 — `runtime/execution.py` holds `BUDGET_US` and `HYSTERESIS_K`

---
id: 021
status: pending
phase: 1
pass_kind: architecture
---

## scope

Move `BUDGET_US` and `HYSTERESIS_K` from `src/substrate/_support/limits.py` to `src/substrate/runtime/execution.py`, where they are the defaults of `Runtime.__init__`. `_support/limits.py` gives both when they are read. The checkable property: each constant is defined once, in `runtime/execution.py`.

## prerequisites

- 020

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Placement of the rest of `_support/`"
- `src/substrate/runtime/execution.py`
- `src/substrate/_support/limits.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- both values are unchanged
- `_support/limits.py` does not import `runtime.execution` while it loads. `runtime/execution.py` imports `runtime/external_event.py`, which imports `_support.limits`; an import at the top of `limits.py` would find `execution` partly loaded and fail.
- `__getattr__` tests the name before it imports. Python asks a module for `__path__` at every `from … import`, and that question must not load `execution`.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/runtime/execution.py`
- `src/substrate/_support/limits.py`

### Edits

`src/substrate/runtime/execution.py`, lines 34–35, old:

```python
from .._support.limits import BUDGET_US, HYSTERESIS_K
from .._support.kinds import RUN_STARTED, RunStatus
```

New:

```python
from .._support.kinds import RUN_STARTED, RunStatus
```

`src/substrate/runtime/execution.py`, line 53 of the file before this card, old:

```python
_QUIESCENCE_POLL_S = 0.01
```

New:

```python
BUDGET_US = 100
HYSTERESIS_K = 3
_QUIESCENCE_POLL_S = 0.01
```

Replace the whole of `src/substrate/_support/limits.py`. As card 020 leaves it, old:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Named constants.

Defaults are the technical spec §19 table; all are configurable at `Runtime(...)`
construction.
"""

from __future__ import annotations

from ..encoding import JSON_SAFE_INT_MAX, JSON_SAFE_INT_MIN
from ..record.framing import FRAME_MAX_BYTES
from ..record.live import POLL_INTERVAL_MS
from ..record.record_writer import SEGMENT_MAX_BYTES
from ..runtime.lifecycle_events import INITIAL_TRIGGER_ID
from ..runtime.payload_resolution import BLOB_THRESHOLD_BYTES

__all__ = [
    "BLOB_THRESHOLD_BYTES",
    "BUDGET_US",
    "FRAME_MAX_BYTES",
    "HYSTERESIS_K",
    "INITIAL_TRIGGER_ID",
    "JSON_SAFE_INT_MAX",
    "JSON_SAFE_INT_MIN",
    "POLL_INTERVAL_MS",
    "SEGMENT_MAX_BYTES",
]

BUDGET_US = 100
HYSTERESIS_K = 3
```

New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Re-exports each limit from its home; the two in `runtime.execution` load when read."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ..encoding import JSON_SAFE_INT_MAX, JSON_SAFE_INT_MIN
from ..record.framing import FRAME_MAX_BYTES
from ..record.live import POLL_INTERVAL_MS
from ..record.record_writer import SEGMENT_MAX_BYTES
from ..runtime.lifecycle_events import INITIAL_TRIGGER_ID
from ..runtime.payload_resolution import BLOB_THRESHOLD_BYTES

if TYPE_CHECKING:
    from ..runtime.execution import BUDGET_US, HYSTERESIS_K

__all__ = [
    "BLOB_THRESHOLD_BYTES",
    "BUDGET_US",
    "FRAME_MAX_BYTES",
    "HYSTERESIS_K",
    "INITIAL_TRIGGER_ID",
    "JSON_SAFE_INT_MAX",
    "JSON_SAFE_INT_MIN",
    "POLL_INTERVAL_MS",
    "SEGMENT_MAX_BYTES",
]


def __getattr__(name: str) -> int:
    if name not in ("BUDGET_US", "HYSTERESIS_K"):
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
    from ..runtime import execution

    value: int = getattr(execution, name)
    return value
```

### Content assertions

- `sh -c 'test "$(grep -cE "^(BUDGET_US|HYSTERESIS_K) = " src/substrate/runtime/execution.py)" = 2'` returns 0
- `sh -c '! grep -qE "^[A-Z_]+ = " src/substrate/_support/limits.py'` returns 0
- `uv run --locked --extra dev --python 3.12 python -c "from substrate._support.limits import BUDGET_US, HYSTERESIS_K; assert (BUDGET_US, HYSTERESIS_K) == (100, 3)"` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/runtime/execution.py src/substrate/_support/limits.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/runtime/execution.py src/substrate/_support/limits.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/runtime/execution.py src/substrate/_support/limits.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/kernel/test_runtime.py tests/kernel/test_runtime_liveness.py tests/kernel/test_liveness.py tests/record/test_topology_manifest.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

Both defaults live in `runtime/execution.py`, the old path gives the same values, and the checks return 0.

## notes

The module `__getattr__` is PEP 562's, as `trigger/__init__.py` uses it today; it goes when the closing cards remove `_support/`. After this card `_support/limits.py` defines no constant. The `record-runtime` group finishes `runtime/execution.py`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
