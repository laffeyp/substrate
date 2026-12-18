# Sprint 038 — `runtime/exceptions.py` holds `_EventCapExceededError`

---
id: 038
status: pending
phase: 1
pass_kind: architecture
---

## scope

Move `_EventCapExceeded` from `src/substrate/runtime/producer_supervisor.py` to `src/substrate/runtime/exceptions.py`, under the name `_EventCapExceededError` and the base `SubstrateError`. The checkable property: the class is defined once, in `runtime/exceptions.py`, and the old name appears nowhere under `src/`.

## prerequisites

- 037

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Errors"
- `src/substrate/runtime/exceptions.py`
- `src/substrate/runtime/producer_supervisor.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- the `ProducerFailed` payload for a breached cap is unchanged: it carries constants and the class's three fields, never the class name

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/runtime/exceptions.py`
- `src/substrate/runtime/producer_supervisor.py`

### Edits

`src/substrate/runtime/exceptions.py`, lines 10–11 as card 037 leaves them, old:

```python
class RecordNotAtRestError(SubstrateError, RuntimeError):
    pass
```

New:

```python
class RecordNotAtRestError(SubstrateError, RuntimeError):
    pass


class _EventCapExceededError(SubstrateError):
    def __init__(self, event_kind: str, limit: int | float, reason: str) -> None:
        super().__init__(f"{event_kind} over its cap of {limit}")
        self.event_kind = event_kind
        self.limit = limit
        self.reason = reason
```

The line numbers below are `src/substrate/runtime/producer_supervisor.py` before this card.

Lines 37–54, old:

```python
from .payload_resolution import Lifecycle
from ..termination.policy import Decision
from ..topology.registration import Registration

BUDGET_EXCEEDED_AXIS_WALL_SECONDS = "wall_seconds"
BUDGET_EXCEEDED_AXIS_EVENT_COUNTS = "event_counts"
BUDGET_EXCEEDED_ERROR_TAG = "budget_exceeded"


class _EventCapExceeded(Exception):
    def __init__(self, event_kind: str, limit: int | float, reason: str) -> None:
        super().__init__(f"{event_kind} over its cap of {limit}")
        self.event_kind = event_kind
        self.limit = limit
        self.reason = reason


class ProducerSupervisor:
```

New:

```python
from .exceptions import _EventCapExceededError
from .payload_resolution import Lifecycle
from ..termination.policy import Decision
from ..topology.registration import Registration

BUDGET_EXCEEDED_AXIS_WALL_SECONDS = "wall_seconds"
BUDGET_EXCEEDED_AXIS_EVENT_COUNTS = "event_counts"
BUDGET_EXCEEDED_ERROR_TAG = "budget_exceeded"


class ProducerSupervisor:
```

Lines 121–122, old:

```python
                        if n > cap.limit:
                            raise _EventCapExceeded(type(obj).__name__, cap.limit, cap.reason)
```

New:

```python
                        if n > cap.limit:
                            raise _EventCapExceededError(type(obj).__name__, cap.limit, cap.reason)
```

Line 158, old:

```python
        except _EventCapExceeded as cap_exc:
```

New:

```python
        except _EventCapExceededError as cap_exc:
```

### Content assertions

- `grep -q "^class _EventCapExceededError(SubstrateError):" src/substrate/runtime/exceptions.py` returns 0
- `sh -c '! grep -rqE --include="*.py" "_EventCapExceeded([^E]|$)" src/substrate'` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/runtime/exceptions.py src/substrate/runtime/producer_supervisor.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/runtime/exceptions.py src/substrate/runtime/producer_supervisor.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/runtime/exceptions.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/runtime/exceptions.py src/substrate/runtime/producer_supervisor.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "runtime/exceptions.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/kernel/test_budget.py tests/kernel/test_budget_wall_seconds.py tests/kernel/test_producer_timeout_error.py tests/kernel/test_runtime_liveness.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

The class lives in `runtime/exceptions.py` under its new name, and the checks return 0.

## notes

The name is private, so nothing outside the module imports it and no re-export is left. `runtime/exceptions.py` is finished here; the `record-runtime` group finishes `producer_supervisor.py`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
