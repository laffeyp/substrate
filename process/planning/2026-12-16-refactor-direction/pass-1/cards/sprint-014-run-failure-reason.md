# Sprint 014 — `runtime/lifecycle_events.py` holds `RunFailureReason`

---
id: 014
status: pending
phase: 1
pass_kind: architecture
---

## scope

Move `RunFailureReason` from `src/substrate/_support/kinds.py` to `src/substrate/runtime/lifecycle_events.py`, whose `RunFinalised.reason` it types. `_support/kinds.py` re-exports it. The checkable property: `RunFailureReason` is defined once, in `runtime/lifecycle_events.py`, and that module imports nothing from `_support`.

## prerequisites

- 013

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Placement of the rest of `_support/`"
- `src/substrate/runtime/lifecycle_events.py`
- `src/substrate/_support/kinds.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- the three string values and every Struct are unchanged
- `lifecycle_events.py` takes its kinds and `InvalidReason` from their homes in this card, because `_support.kinds` now imports `lifecycle_events`, and the old import would close a cycle

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/runtime/lifecycle_events.py`
- `src/substrate/_support/kinds.py`

### Edits

`src/substrate/runtime/lifecycle_events.py`, lines 48–71, old:

```python
from typing import Any, ClassVar

from msgspec import UNSET, Struct, UnsetType

from .._support.kinds import (
    INJECTION_APPLIED,
    INPUT_BUILD_FAILED,
    PREDICATE_QUARANTINED,
    PRODUCER_CANCELLED,
    PRODUCER_COMPLETED,
    PRODUCER_EMITTED_INVALID,
    PRODUCER_FAILED,
    PRODUCER_STARTED,
    RUN_FINALISED,
    RUN_STARTED,
    TERMINATION_MATCHED,
    TRIGGER_FIRED,
    InvalidReason,
    RunFailureReason,
)
from ..event import ProducerRef


class Fingerprint(Struct, frozen=True):
```

New:

```python
from enum import StrEnum
from typing import Any, ClassVar

from msgspec import UNSET, Struct, UnsetType

from ..encoding import InvalidReason
from ..event import ProducerRef
from ..event.kinds import (
    INJECTION_APPLIED,
    INPUT_BUILD_FAILED,
    PREDICATE_QUARANTINED,
    PRODUCER_CANCELLED,
    PRODUCER_COMPLETED,
    PRODUCER_EMITTED_INVALID,
    PRODUCER_FAILED,
    PRODUCER_STARTED,
    RUN_FINALISED,
    RUN_STARTED,
    TERMINATION_MATCHED,
    TRIGGER_FIRED,
)


class RunFailureReason(StrEnum):
    VIEW_FAILURE = "view_failure"
    KERNEL_ERROR = "kernel_error"
    STUCK_QUIESCENT = "stuck_quiescent"


class Fingerprint(Struct, frozen=True):
```

The line numbers below are `src/substrate/_support/kinds.py` as card 013 leaves it.

Lines 3–23, old:

```python
"""The reserved lifecycle vocabulary.

The reserved-namespace rule and the twelve lifecycle kinds are from
kernel v15 / product F-LIFE-1 / the locked vocabulary process/signals/current.json
(the version chain is additive; each file sits beside the last, no deletions).

Two versions move independently here. The EMITTED-SIGNAL vocabulary — the twelve
`substrate.*` lifecycle kinds and their payloads, which `RunStarted.config.vocab_version`
stamps onto every record — is at 0.8 (`VOCAB_VERSION` below). The DECLARATION vocabulary —
Topology, Trigger, Body, Fragment, Initial, Join as design entities, plus the session View
names — is at 0.8 (`current.json` -> `0.8.json`). v0.5 to v0.7 changed no lifecycle kind
(their rationale docs) and left the emitted stamp at 0.4. v0.8 adds `RunStarted.previous_run_id`
and states the run boundary per run; building blocks B9 emits it and sets the stamp to 0.8.
`tests/kernel/test_vocabulary_parity.py` gates the twelve kinds against `kernel/lifecycle.py`.
"""

from __future__ import annotations

from enum import StrEnum

from ..encoding import InvalidReason
```

New:

```python
"""Re-exports the kind strings and run enums from their homes, and holds `FAILURE_KINDS`."""

from __future__ import annotations

from ..encoding import InvalidReason
```

Lines 40–42, old:

```python
)
from ..runtime.run_result import RunPhase, RunStatus
from ..utils import RESERVED_PREFIX, is_reserved
```

New:

```python
)
from ..runtime.lifecycle_events import RunFailureReason
from ..runtime.run_result import RunPhase, RunStatus
from ..utils import RESERVED_PREFIX, is_reserved
```

Lines 66–78, the end of the file, old:

```python
    "is_reserved",
]


class RunFailureReason(StrEnum):
    VIEW_FAILURE = "view_failure"
    KERNEL_ERROR = "kernel_error"
    STUCK_QUIESCENT = "stuck_quiescent"


FAILURE_KINDS: frozenset[str] = frozenset(
    {PRODUCER_FAILED, INPUT_BUILD_FAILED, PREDICATE_QUARANTINED, PRODUCER_EMITTED_INVALID}
)
```

New:

```python
    "is_reserved",
]

FAILURE_KINDS: frozenset[str] = frozenset(
    {PRODUCER_FAILED, INPUT_BUILD_FAILED, PREDICATE_QUARANTINED, PRODUCER_EMITTED_INVALID}
)
```

### Content assertions

- `grep -q "^class RunFailureReason(StrEnum):" src/substrate/runtime/lifecycle_events.py` returns 0
- `sh -c '! grep -q "_support" src/substrate/runtime/lifecycle_events.py'` returns 0
- `sh -c '! grep -qE "^class " src/substrate/_support/kinds.py'` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/runtime/lifecycle_events.py src/substrate/_support/kinds.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/runtime/lifecycle_events.py src/substrate/_support/kinds.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/runtime/lifecycle_events.py src/substrate/_support/kinds.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/kernel/test_lifecycle_structs.py tests/kernel/test_vocabulary_parity.py tests/kernel/test_runtime_liveness.py tests/kernel/test_failure_frames.py tests/kernel/test_typed_topology.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

`RunFailureReason` lives in `runtime/lifecycle_events.py`, the old path gives the same enum, and the checks return 0.

## notes

`FAILURE_KINDS` stays defined in `_support/kinds.py`: its home, `cli/utils.py`, belongs to the `cli-tools` group. The `record-runtime` group finishes `lifecycle_events.py`, its docstring included.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
