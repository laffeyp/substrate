# Sprint 026 — `view/definition.py` holds `ViewShape`

---
id: 026
status: pending
phase: 1
pass_kind: architecture
---

## scope

Move `ViewShape` from `src/substrate/_support/contracts.py` to `src/substrate/view/definition.py`. `_support/contracts.py` re-exports it. `view/definition.py` also re-exports `ViewName` by name, which card 027 needs. The checkable property: `ViewShape` is defined once, in `view/definition.py`.

## prerequisites

- 025

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Placement of the rest of `_support/`"
- `src/substrate/view/definition.py`
- `src/substrate/_support/contracts.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- `view/` imports `event`, `_support.names` and `_support.kinds`, none of which reaches `_support.contracts`; no cycle

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/view/definition.py`
- `src/substrate/_support/contracts.py`

### Edits

`src/substrate/view/definition.py`, lines 9–14, old:

```python
from typing import Any

from .._support.names import ViewName


# NOTE: To me, the view is connected to a bus always, by the Topology. Why then is the bus not a
```

New:

```python
from typing import Any, Protocol, runtime_checkable

from .._support.names import ViewName as ViewName
from ..event import Event, Subscription


@runtime_checkable
class ViewShape(Protocol):
    subscription: Subscription
    deterministic: bool

    def update(self, event: Event) -> None: ...
    def value(self) -> Any: ...


# NOTE: To me, the view is connected to a bus always, by the Topology. Why then is the bus not a
```

`src/substrate/_support/contracts.py`, lines 14–19 as card 025 leaves them, old:

```python
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any, Protocol, runtime_checkable

from ..event import Event, Subscription
from ..producer.definition import EmbeddedShape, ProducerFactory, ProducerShape
```

New:

```python
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

from ..event import Event
from ..producer.definition import EmbeddedShape, ProducerFactory, ProducerShape
from ..view.definition import ViewShape
```

`src/substrate/_support/contracts.py`, lines 30–40 as card 025 leaves them, old:

```python
@runtime_checkable
class ViewShape(Protocol):
    subscription: Subscription
    deterministic: bool

    def update(self, event: Event) -> None: ...
    def value(self) -> Any: ...


@dataclass(frozen=True)
class TriggerContext:
```

New:

```python
@dataclass(frozen=True)
class TriggerContext:
```

### Content assertions

- `grep -q "^class ViewShape(Protocol):" src/substrate/view/definition.py` returns 0
- `sh -c '! grep -q "^class ViewShape" src/substrate/_support/contracts.py'` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/view/definition.py src/substrate/_support/contracts.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/view/definition.py src/substrate/_support/contracts.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/view/definition.py src/substrate/_support/contracts.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/kernel/test_to_registration.py tests/kernel/test_typed_topology.py tests/record/test_inspect.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

`ViewShape` lives in `view/definition.py`, the old path gives the same protocol, and the checks return 0.

## notes

`view/__init__.py` loads `view/standard.py`, which imports `_support.names`. So `ViewName` cannot move until `view/standard.py` takes it from `view/definition.py`: card 027 does that, card 028 moves `ViewName` and finishes this module.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
