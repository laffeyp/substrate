---
id: 139
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 139 — outside events use the Bus's resolution, and the face of `runtime/` holds its old public forms

## scope

`runtime/external_event.py` takes the resolved event from `bus/resolution.py`, and its docstring says the form is deprecated. `runtime/__init__.py` names only what `runtime/` still gives: the outside events, their error, and the result of a run. No module that runs then imports `payload_resolution`, `subscription_index` or `trigger_firing`.

## prerequisites

- 008 (changes `runtime/external_event.py`)
- 127 (creates `bus/resolution.py`)
- 136, 137 (remove the old `Runtime` and the old `Bus`, which imported the old modules)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/PLAN-2026-12-16-refactor-direction-r4.md`, pass 3, the row of outside events
- `src/substrate/runtime/external_event.py`
- `src/substrate/runtime/__init__.py`
- `src/substrate/bus/resolution.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The frame an outside event leaves is the same from each of its three doors.
- `from substrate.runtime.external_event import ExternalEvent, RecordNotAtRestError, append_at_rest` keeps working.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/runtime/external_event.py`
- `src/substrate/runtime/__init__.py`

### Edits

**`src/substrate/runtime/external_event.py`**, line 3. Old:

```python
"""An application event from outside the run: injected, given on resume, or appended at rest."""
```

New:

```python
"""An event from outside a run, the deprecated form that an input Producer replaces."""
```

**`src/substrate/runtime/external_event.py`**, the imports, as card 008 leaves them. Old:

```python
from ..encoding import SafeCanonical, try_canonical
from ..event import Event
from ..event.kinds import (
    RESERVED_PREFIX,
    RUN_FINALISED,
    RUN_STARTED,
    TERMINATION_MATCHED,
    VOCAB_VERSION,
    is_reserved,
    lifecycle_schema,
)
```

New:

```python
from ..bus.resolution import (
    ExternalEmission,
    ResolvedEvent,
    resolve_external,
    resolve_lifecycle,
)
from ..encoding import SafeCanonical, try_canonical
from ..event import Event
from ..event.kinds import (
    RESERVED_PREFIX,
    RUN_FINALISED,
    RUN_STARTED,
    TERMINATION_MATCHED,
    VOCAB_VERSION,
    is_reserved,
)
```

**`src/substrate/runtime/external_event.py`**, the last import, as card 008 leaves it. Old:

```python
from .exceptions import RecordNotAtRestError as RecordNotAtRestError
from .payload_resolution import ResolvedEvent, offload_payload, resolve_lifecycle
```

New:

```python
from .exceptions import RecordNotAtRestError as RecordNotAtRestError
```

**`src/substrate/runtime/external_event.py`**, the comment over `ExternalEvent`. Old:

```python
# NOTE: This is also an odd confusion of the concept... Producers produce events... there is no need
# to make up an external event class outside of the core Topology. It should be a standard producer
# kind.
@dataclass(frozen=True)
class ExternalEvent:
```

New:

```python
@dataclass(frozen=True)
class ExternalEvent:
```

**`src/substrate/runtime/external_event.py`**, in `append_at_rest`, as card 008 leaves it. Old:

```python
            recorded_payload, live_payload = offload_payload(record, canonical)
            added = ResolvedEvent(
                kind=external.kind,
                schema=lifecycle_schema(external.kind),
                producer=None,
                recorded_payload=recorded_payload,
                live_payload=live_payload,
            )
```

New:

```python
            added = resolve_external(record, ExternalEmission(external.kind, canonical))
```

**`src/substrate/runtime/__init__.py`**, lines 3–36, the rest of the file. Old:

```python
"""The runtime: payload resolution, Trigger firing, outside events, and a run's phase and result."""

from .exceptions import RecordNotAtRestError
from .external_event import ExternalEvent, append_at_rest
from .payload_resolution import (
    BLOB_THRESHOLD_BYTES,
    Emission,
    ExternalEmission,
    ResolvedEvent,
    resolve_lifecycle,
    resolve_pending,
)
from .run_result import CURRENT_RUNTIME, RunPhase, RunResult, RunStatus, current_record_root
from .subscription_index import SubscriptionIndex
from .trigger_firing import Firing

__all__ = [
    "BLOB_THRESHOLD_BYTES",
    "CURRENT_RUNTIME",
    "Emission",
    "ExternalEmission",
    "ExternalEvent",
    "Firing",
    "RecordNotAtRestError",
    "ResolvedEvent",
    "RunPhase",
    "RunResult",
    "RunStatus",
    "SubscriptionIndex",
    "append_at_rest",
    "current_record_root",
    "resolve_lifecycle",
    "resolve_pending",
]
```

New:

```python
"""Deprecated forms and old paths of a run, kept for the modules that still import them."""

from .exceptions import RecordNotAtRestError
from .external_event import ExternalEvent, append_at_rest
from .run_result import CURRENT_RUNTIME, RunPhase, RunResult, RunStatus, current_record_root

__all__ = [
    "CURRENT_RUNTIME",
    "ExternalEvent",
    "RecordNotAtRestError",
    "RunPhase",
    "RunResult",
    "RunStatus",
    "append_at_rest",
    "current_record_root",
]
```

### Content assertions

- `uv run --locked --extra dev --python 3.12 python -c "import sys, substrate; raise SystemExit(any(f'substrate.runtime.{name}' in sys.modules for name in ('subscription_index', 'trigger_firing', 'run_start', 'run_finalisation', 'payload_resolution', 'producer_input')))"`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/runtime/external_event.py src/substrate/runtime/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/runtime/external_event.py src/substrate/runtime/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/runtime/test_append_at_rest.py tests/runtime/test_external_event.py tests/runtime/test_inject_event.py tests/runtime/test_resume.py tests/runtime/test_run_finalised_is_terminal.py tests/test_structure.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 5: the face names what the package gives.
- 12: `resolve_external` does what `append_at_rest` wrote out again.

## done criteria

The outside events use the Bus's resolution, and importing substrate loads none of the old run's modules.

## notes

The `NOTE` is comment 11; card 149 writes the input Producer that answers it, and the form stays until pass 6.

`git grep -nP "substrate\.runtime import|from \.+runtime import"` finds no importer of a name the face drops, in either repository.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
