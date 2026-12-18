# Sprint 057 — the termination context holds an `Event`

---
id: 057
status: pending
phase: 2
pass_kind: architecture
---

## scope

In `termination/policy.py`, `TermContext.event` is typed `Event | None`, and `TerminationPolicy.finalisation_payload` returns `object`. The checkable property: `ANN401` finds nothing in the file, and `mypy` holds every reader of `TermContext.event` to the Event.

## prerequisites

- none

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-2/FORM.md`, section 7
- `src/substrate/event/event.py`
- `src/substrate/termination/policy.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- every policy decides as it does today
- the recorded finalisation payload is unchanged

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/termination/policy.py`

### Edits

Lines 7–10, old:

```python
import enum
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any
```

New:

```python
import enum
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from ..event import Event
```

Lines 20–22, old:

```python
@dataclass(frozen=True)
class TermContext:
    event: Any
```

New:

```python
@dataclass(frozen=True)
class TermContext:
    event: Event | None
```

Line 56, old:

```python
    def finalisation_payload(self, ctx: TermContext) -> Any | None:
```

New:

```python
    def finalisation_payload(self, ctx: TermContext) -> object:
```

### Content assertions

- `grep -Fq "    event: Event | None" src/substrate/termination/policy.py` returns 0
- `grep -Fq "def finalisation_payload(self, ctx: TermContext) -> object:" src/substrate/termination/policy.py` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/termination/policy.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/termination/policy.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --select ANN401 src/substrate/termination/policy.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/runtime/test_robustness_failures.py tests/runtime/test_cancel_others.py tests/topology/test_typed_topology.py` returns 0

## rules

- 16: `event: Event | None` is what `RunTerminator.consult` puts there; its own parameter has that type at `runtime/run_terminator.py:31`.
- 16: `-> object` says a finalisation may give any value; `finalisation_payloads` checks it with `try_canonical`.

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

The context and the payload have their types, and the checks return 0.

## notes

Form section 7: case 4 for the finding on `finalisation_payload`. `TermContext.event` is a field, so `ANN401` does not report it. Its type is needed by card 058, whose function reads it. In the library only `finalise_on` and `completed` read the field. `event/` imports nothing from `termination/`, so no cycle closes.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
