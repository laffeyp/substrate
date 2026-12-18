# Sprint 109 — Finish the two modules of conformance checks

---
id: 109
status: pending
phase: 1
pass_kind: architecture
---

## scope

Finish `src/substrate/conformance/run_checks.py` and `src/substrate/conformance/record_checks.py`: each opens with one plain sentence and imports every name from its home in the form, and `record_checks.py` imports `locking` and `measure_append_rate` at the top. Verifiable property: both modules pass the structure test and the form lint.

## prerequisites

- 004 (defines `BusLockedError` and `ProducerNotFound` in `src/substrate/exceptions.py`)
- 009 (defines `InvalidReason` in `src/substrate/encoding.py`)
- 012 (creates `src/substrate/event/kinds.py`)
- 013 (defines `RunStatus` in `src/substrate/runtime/run_result.py`)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md` ("Imports of `_support` outside the library", "Tooling, as installed")
- `src/substrate/conformance/run_checks.py`
- `src/substrate/conformance/record_checks.py`

## signal contract

### Emits

none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No check's condition, number, name or message changes.

## artifact contract

### Files created

none

### Files modified

- `src/substrate/conformance/run_checks.py`
- `src/substrate/conformance/record_checks.py`

### Steps

**1.** `src/substrate/conformance/run_checks.py`, lines 2–25, old:

```python
# Copyright (C) 2026 Peter Laffey

from __future__ import annotations

import time
from collections.abc import AsyncIterator
from pathlib import Path
from typing import Any

from msgspec import Struct

from .._support.kinds import (
    PREDICATE_QUARANTINED,
    PRODUCER_COMPLETED,
    PRODUCER_EMITTED_INVALID,
    PRODUCER_FAILED,
    RUN_FINALISED,
    TERMINATION_MATCHED,
    TRIGGER_FIRED,
    InvalidReason,
    RunStatus,
)

from ..producer.definition import Producer
```

new:

```python
# Copyright (C) 2026 Peter Laffey
"""Holds conformance checks 1 to 9 and the counter topology the checks share."""

from __future__ import annotations

import time
from collections.abc import AsyncIterator
from pathlib import Path
from typing import Any

from msgspec import Struct

from ..encoding import InvalidReason
from ..event.kinds import (
    PREDICATE_QUARANTINED,
    PRODUCER_COMPLETED,
    PRODUCER_EMITTED_INVALID,
    PRODUCER_FAILED,
    RUN_FINALISED,
    TERMINATION_MATCHED,
    TRIGGER_FIRED,
)
from ..producer.definition import Producer
```

**2.** `src/substrate/conformance/run_checks.py`, line 34, old:

```python
from ..runtime.lifecycle_events import ProducerFailed
```

new:

```python
from ..runtime.lifecycle_events import ProducerFailed
from ..runtime.run_result import RunStatus
```

**3.** `src/substrate/conformance/record_checks.py`, lines 2–26, old:

```python
# Copyright (C) 2026 Peter Laffey

from __future__ import annotations

import time
from collections.abc import AsyncIterator
from pathlib import Path
from typing import Any

from .._support.kinds import INPUT_BUILD_FAILED, PRODUCER_COMPLETED, PRODUCER_STARTED
from ..producer.definition import Producer
from ..topology.definition import Initial, Topology
from ..trigger import Trigger
from .._support.errors import BusLockedError, ProducerNotFound
from ..termination.policy import quiescence
from ..termination.recipes import threshold_count
from ..runtime.execution import Runtime
from ..trigger import PerEvent
from ..view.standard import KindCount
from ..record.projections.provenance import trace_ancestry, view_at
from ..record.projections.divergence import first_divergence
from ..record.replay import replay
from ..record.record_reader import read_record
from .result import CheckResult, Status
from .run_checks import BASIC, COUNTER, CountReached
```

new:

```python
# Copyright (C) 2026 Peter Laffey
"""Holds conformance checks 10 to 17, from the lock on a record to a failed input build."""

from __future__ import annotations

import time
from collections.abc import AsyncIterator
from pathlib import Path
from typing import Any

from ..event.kinds import INPUT_BUILD_FAILED, PRODUCER_COMPLETED, PRODUCER_STARTED
from ..producer.definition import Producer
from ..topology.definition import Initial, Topology
from ..trigger import Trigger
from ..exceptions import BusLockedError, ProducerNotFound
from ..termination.policy import quiescence
from ..termination.recipes import threshold_count
from ..runtime.execution import Runtime
from ..trigger import PerEvent
from ..view.standard import KindCount
from ..record import locking
from ..record.projections.provenance import trace_ancestry, view_at
from ..record.projections.divergence import first_divergence
from ..record.replay import replay
from ..record.record_reader import read_record
from .performance import measure_append_rate
from .result import CheckResult, Status
from .run_checks import BASIC, COUNTER, CountReached
```

**4.** `src/substrate/conformance/record_checks.py`, lines 29–32, old:

```python
async def check_10_locking(root: Path) -> CheckResult:
    from ..record import locking

    persist = root.parent / "c10-persist"
```

new:

```python
async def check_10_locking(root: Path) -> CheckResult:
    persist = root.parent / "c10-persist"
```

**5.** `src/substrate/conformance/record_checks.py`, lines 142–145, old:

```python
async def check_15_perf(root: Path) -> CheckResult:
    from .performance import measure_append_rate

    rate, n = await measure_append_rate(root)
```

new:

```python
async def check_15_perf(root: Path) -> CheckResult:
    rate, n = await measure_append_rate(root)
```

### Content assertions

- `grep -qx 'from ..runtime.run_result import RunStatus' src/substrate/conformance/run_checks.py`
- `grep -qx 'from .performance import measure_append_rate' src/substrate/conformance/record_checks.py`
- `sh -c '! grep -n "_support" src/substrate/conformance/run_checks.py src/substrate/conformance/record_checks.py'`

### Command exit codes

Each returns 0. `RUN` stands for `uv run --locked --extra dev --python 3.12`.

- `RUN ruff check src/substrate/conformance/run_checks.py src/substrate/conformance/record_checks.py`
- `RUN ruff format --check src/substrate/conformance/run_checks.py src/substrate/conformance/record_checks.py`
- `RUN ruff check --config ruff-form.toml src/substrate/conformance/run_checks.py src/substrate/conformance/record_checks.py`
- `RUN mypy src/substrate/conformance/run_checks.py src/substrate/conformance/record_checks.py`
- `RUN pytest tests/test_structure.py --runxfail -k "conformance/run_checks.py or conformance/record_checks.py"`
- `RUN pytest tests/conformance/test_conformance.py`

## done criteria

Both modules meet the form, and the 17 checks give the results they gave before.

## notes

- `conformance/performance.py` imports neither `record_checks` nor `report`, and `record/locking.py` imports nothing from `conformance`, so the two imports at the top close no cycle.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] `Emits` names no tag; the card is behavior-preserving.
- [x] Assertions and commands run as written.
- [x] Observation contract not required (`architecture`).
- [x] Two files, one concept.
