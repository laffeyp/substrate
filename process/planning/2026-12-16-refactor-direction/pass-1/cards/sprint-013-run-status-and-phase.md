# Sprint 013 — `runtime/run_result.py` holds `RunStatus` and `RunPhase`

---
id: 013
status: pending
phase: 1
pass_kind: architecture
---

## scope

Move `RunStatus` and `RunPhase` from `src/substrate/_support/kinds.py` to `src/substrate/runtime/run_result.py`. `_support/kinds.py` re-exports both. `run_result.py`'s docstring names what it now holds, which finishes the module. The checkable property: each enum is defined once, in `runtime/run_result.py`.

## prerequisites

- 012

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Placement of the rest of `_support/`"
- `src/substrate/runtime/run_result.py`
- `src/substrate/_support/kinds.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- every enum value and `RunPhase.is_terminal` are unchanged
- `run_result.py` imports only `event` at run time, and `runtime/__init__.py` holds only a docstring, so `_support.kinds` → `runtime.run_result` closes no cycle

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/runtime/run_result.py`
- `src/substrate/_support/kinds.py`

### Edits

`src/substrate/runtime/run_result.py`, line 3, old:

```python
"""`RunResult` and the ambient reads of the run a coroutine executes in."""
```

New:

```python
"""A run's status, phase and result, and the ambient reads of the run a coroutine is in."""
```

`src/substrate/runtime/run_result.py`, lines 7–20, old:

```python
import contextvars
from pathlib import Path
from typing import TYPE_CHECKING, Any

from msgspec import Struct

from .._support.kinds import RunStatus
from ..event import Event

if TYPE_CHECKING:
    from .execution import Runtime


class RunResult(Struct, frozen=True):
```

New:

```python
import contextvars
from enum import StrEnum
from pathlib import Path
from typing import TYPE_CHECKING, Any

from msgspec import Struct

from ..event import Event

if TYPE_CHECKING:
    from .execution import Runtime


class RunStatus(StrEnum):
    INCOMPLETE = "incomplete"
    PAUSED = "paused"
    FINALISED = "finalised"
    FAILED = "failed"


class RunPhase(StrEnum):
    RUNNING = "running"
    PAUSED = RunStatus.PAUSED.value
    FINALISED = RunStatus.FINALISED.value
    FAILED = RunStatus.FAILED.value

    @property
    def is_terminal(self) -> bool:
        return self in (RunPhase.FINALISED, RunPhase.FAILED)


class RunResult(Struct, frozen=True):
```

The line numbers below are `src/substrate/_support/kinds.py` as card 012 leaves it.

Lines 21–24, old:

```python
import enum as _enum
from enum import StrEnum

from ..encoding import InvalidReason
```

New:

```python
from enum import StrEnum

from ..encoding import InvalidReason
```

Lines 43–45, old:

```python
)

__all__ = [
```

New:

```python
)
from ..runtime.run_result import RunPhase, RunStatus

__all__ = [
```

Lines 71–78, old:

```python
class RunStatus(StrEnum):
    INCOMPLETE = "incomplete"
    PAUSED = "paused"
    FINALISED = "finalised"
    FAILED = "failed"


class RunFailureReason(StrEnum):
```

New:

```python
class RunFailureReason(StrEnum):
```

Lines 84–97, the end of the file, old:

```python
FAILURE_KINDS: frozenset[str] = frozenset(
    {PRODUCER_FAILED, INPUT_BUILD_FAILED, PREDICATE_QUARANTINED, PRODUCER_EMITTED_INVALID}
)


class RunPhase(_enum.StrEnum):
    RUNNING = "running"
    PAUSED = RunStatus.PAUSED.value
    FINALISED = RunStatus.FINALISED.value
    FAILED = RunStatus.FAILED.value

    @property
    def is_terminal(self) -> bool:
        return self in (RunPhase.FINALISED, RunPhase.FAILED)
```

New:

```python
FAILURE_KINDS: frozenset[str] = frozenset(
    {PRODUCER_FAILED, INPUT_BUILD_FAILED, PREDICATE_QUARANTINED, PRODUCER_EMITTED_INVALID}
)
```

### Content assertions

- `sh -c 'test "$(grep -cE "^class (RunStatus|RunPhase)\(StrEnum\):" src/substrate/runtime/run_result.py)" = 2'` returns 0
- `sh -c '! grep -qE "^class (RunStatus|RunPhase)" src/substrate/_support/kinds.py'` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/runtime/run_result.py src/substrate/_support/kinds.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/runtime/run_result.py src/substrate/_support/kinds.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/runtime/run_result.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/runtime/run_result.py src/substrate/_support/kinds.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "runtime/run_result.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/kernel/test_runtime_liveness.py tests/kernel/test_runtime.py tests/kernel/test_typed_topology.py tests/record/test_runs_on_a_record.py tests/record/test_record_integrity.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

Both enums live in `runtime/run_result.py`, the old path gives the same enums, and the checks return 0.

## notes

`runtime/run_result.py` is finished here: no later card changes it.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
