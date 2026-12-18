# Sprint 722 — `bus.py` becomes the package `bus/`

```yaml
---
id: 722
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: move. Written against substrate `61e620a5`.

## scope

Move `src/substrate/bus.py` with `git mv` to `src/substrate/bus/_bus.py`, its thirteen relative imports gaining a dot, and add `src/substrate/bus/__init__.py`, which imports `Bus` from `._bus` and lists it in `__all__`. The Bus is one class with one concern, the single writer and its append cycle, so the part has one private module. The property to check: `substrate.bus` is a package, its `__all__` is `["Bus"]`, and `substrate.bus.Bus` is the class `substrate.bus._bus` defines.

## prerequisites

- none (substrate `61e620a5`). The card holds whether or not cards 700–721 have run: it names the other parts only by module path.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/bus.py`

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- `src/substrate/bus.py`

### Invariants

- `process/signals/current.json` is not modified.
- Only the import lines below change in the moved file; the class, the NOTE comment, `_STUCK_QUIESCENT_POLLS` and both `noqa: BLE001` lines are carried unchanged.
- `pyproject.toml` is not changed: its contracts name `substrate.bus`, which import-linter reads as the package and every module under it.

## artifact contract

### Files created

- `src/substrate/bus/__init__.py`

### Files modified

- `src/substrate/bus.py` (moved to `src/substrate/bus/_bus.py`)

### Steps

1. `mkdir src/substrate/bus`
2. `git mv src/substrate/bus.py src/substrate/bus/_bus.py`
3. In `src/substrate/bus/_bus.py`, lines 13–37:

   Old:

```python
from .event import (
    LIFECYCLE_SCHEMA_VERSION,
    INJECTION_APPLIED,
    INPUT_BUILD_FAILED,
    PRODUCER_CANCELLED,
    PRODUCER_COMPLETED,
    PRODUCER_FAILED,
    PRODUCER_STARTED,
    RUN_FINALISED,
    RunFailureReason,
)
from .encoding import content_hash
from .exceptions import ReentrantAppendError, describe_error
from .trigger import TriggerContext
from .record.sidecar import DiagnosticSidecar
from .event import Event, ProducerRef, build_envelope
from .event import RunPhase
from .runtime.trigger_firing import Firing
from .runtime.payload_resolution import Emission, Lifecycle, resolve_pending
from .runtime.subscription_index import SubscriptionIndex

if TYPE_CHECKING:
    from .record.record_writer import RecordWriter
    from .runtime.execution import Runtime
    from .topology.registration import Registration
```

   New:

```python
from ..event import (
    LIFECYCLE_SCHEMA_VERSION,
    INJECTION_APPLIED,
    INPUT_BUILD_FAILED,
    PRODUCER_CANCELLED,
    PRODUCER_COMPLETED,
    PRODUCER_FAILED,
    PRODUCER_STARTED,
    RUN_FINALISED,
    RunFailureReason,
)
from ..encoding import content_hash
from ..exceptions import ReentrantAppendError, describe_error
from ..trigger import TriggerContext
from ..record.sidecar import DiagnosticSidecar
from ..event import Event, ProducerRef, build_envelope
from ..event import RunPhase
from ..runtime.trigger_firing import Firing
from ..runtime.payload_resolution import Emission, Lifecycle, resolve_pending
from ..runtime.subscription_index import SubscriptionIndex

if TYPE_CHECKING:
    from ..record.record_writer import RecordWriter
    from ..runtime.execution import Runtime
    from ..topology.registration import Registration
```

4. Create `src/substrate/bus/__init__.py` with exactly this text:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The Bus part: its public name, from the private module beside this file."""

from ._bus import Bus

__all__ = ["Bus"]
```

### Content assertions

- `test ! -e src/substrate/bus.py` returns 0.
- `sh -c "! grep -qE 'from \.[a-z]' src/substrate/bus/_bus.py"` returns 0.
- `grep -c '^from \.\.' src/substrate/bus/_bus.py` prints `10`.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate, substrate.bus as m, substrate.bus._bus as b, substrate.runtime.execution as x; assert hasattr(m, '__path__'); assert m.__all__ == ['Bus']; assert m.Bus is b.Bus is substrate.Bus is x.Bus; assert b._STUCK_QUIESCENT_POLLS == 2"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/bus/__init__.py src/substrate/bus/_bus.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/bus/__init__.py src/substrate/bus/_bus.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/bus/__init__.py src/substrate/bus/_bus.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests research/tests --collect-only -q`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel tests/library tests/topology tests/test_public_api.py -q`

## observation contract

- No record changes by design: the append cycle is the same code. The run records, conformance and the full suite run at the pass close (checklist G).

## done criteria

`substrate.bus` is a package stating `Bus`, the code sits in `bus/_bus.py` with its history, and every command above returns 0.

## notes

- Deck `DECK-layout-parts.md`, part Bus; Settled 1 (a private module is named for the main name it holds) and 2 (`bus.py` had no `__all__`; `Bus` was its one public name).
- The `x.Bus` check reads `substrate.runtime.execution`, which imports `Bus` (`from ..bus import Bus`) and constructs it; the import cycle between the Bus and the runtime is the same as before, since `substrate.bus` is partly initialised at the same point of the import in both layouts.
- The count of 10 is of lines that begin `from ..` at column 0: `..event` three times, `..encoding`, `..exceptions`, `..trigger`, `..record.sidecar` and the three `..runtime` modules. The three imports under `TYPE_CHECKING` are indented and not counted; ten plus three is the thirteen of the scope.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
