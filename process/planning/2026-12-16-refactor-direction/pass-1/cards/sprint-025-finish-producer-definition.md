# Sprint 025 — finish `producer/definition.py`: it holds the Producer shapes

---
id: 025
status: pending
phase: 1
pass_kind: architecture
---

## scope

Move `ProducerShape`, `ProducerFactory` and `EmbeddedShape` from `src/substrate/_support/contracts.py` to `src/substrate/producer/definition.py`, and give that module its one-sentence docstring. `_support/contracts.py` re-exports the three. The checkable property: each is defined once, in `producer/definition.py`.

## prerequisites

- 011, 024

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Placement of the rest of `_support/`"
- `src/substrate/producer/definition.py`
- `src/substrate/_support/contracts.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- `isinstance(p, EmbeddedShape)` in `topology/definition.py` gives the same answers
- of `substrate`, `producer/definition.py` imports only `event` and `utils` at run time; no cycle

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/producer/definition.py`
- `src/substrate/_support/contracts.py`

### Edits

`src/substrate/producer/definition.py`, lines 3–13 as card 024 leaves them, old:

```python
"""Producer, Body, ContextBody — the authoring surface for a Producer declaration
(r4:907). Split out of declaration.py in stage 12."""

from __future__ import annotations

from collections.abc import AsyncIterator, Callable
from dataclasses import dataclass
from enum import StrEnum
from typing import Any, NewType, Protocol, TYPE_CHECKING

from ..utils import kebab
```

New:

```python
"""Producer, the body it is declared from, and the shapes the runtime drives it through."""

from __future__ import annotations

from collections.abc import AsyncIterable, AsyncIterator, Callable
from dataclasses import dataclass
from enum import StrEnum
from typing import Any, NewType, Protocol, TYPE_CHECKING, runtime_checkable

from ..event import Event
from ..utils import kebab
```

`src/substrate/producer/definition.py`, lines 25–30 as card 024 leaves them, old:

```python
class ContextBody[In, Out](Protocol):
    def __call__(self, input: In, run: Any, /) -> AsyncIterator[Out]: ...


@dataclass(frozen=True)
class Producer[In, Out]:
```

New:

```python
class ContextBody[In, Out](Protocol):
    def __call__(self, input: In, run: Any, /) -> AsyncIterator[Out]: ...


@runtime_checkable
class ProducerShape(Protocol):
    def __call__(self, input: Any) -> AsyncIterable[Event]: ...


ProducerFactory = Callable[[], ProducerShape]


@runtime_checkable
class EmbeddedShape(Protocol):
    @property
    def export_map(self) -> dict[str, str]: ...

    def start(self) -> ProducerShape: ...


@dataclass(frozen=True)
class Producer[In, Out]:
```

`src/substrate/_support/contracts.py`, lines 14–38, old:

```python
from collections.abc import AsyncIterable, Callable, Mapping
from dataclasses import dataclass
from typing import Any, Protocol, runtime_checkable

from ..event import Event, Subscription


@runtime_checkable
class ProducerShape(Protocol):
    def __call__(self, input: Any) -> AsyncIterable[Event]: ...


ProducerFactory = Callable[[], ProducerShape]


@runtime_checkable
class EmbeddedShape(Protocol):
    @property
    def export_map(self) -> dict[str, str]: ...

    def start(self) -> ProducerShape: ...


@runtime_checkable
class ViewShape(Protocol):
```

New:

```python
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any, Protocol, runtime_checkable

from ..event import Event, Subscription
from ..producer.definition import EmbeddedShape, ProducerFactory, ProducerShape

__all__ = [
    "EmbeddedShape",
    "ProducerFactory",
    "ProducerShape",
    "TriggerContext",
    "ViewShape",
]


@runtime_checkable
class ViewShape(Protocol):
```

### Content assertions

- `sh -c 'test "$(grep -cE "^(class ProducerShape|class EmbeddedShape|ProducerFactory = )" src/substrate/producer/definition.py)" = 3'` returns 0
- `sh -c '! grep -qE "^(class ProducerShape|class EmbeddedShape|ProducerFactory = )" src/substrate/_support/contracts.py'` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/producer/definition.py src/substrate/_support/contracts.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/producer/definition.py src/substrate/_support/contracts.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/producer/definition.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/producer/definition.py src/substrate/_support/contracts.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "producer/definition.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/kernel/test_producer_runs_from_declaration.py tests/kernel/test_declaration_state_shared.py tests/kernel/test_typed_topology.py tests/kernel/test_to_registration.py tests/library/test_composition.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

`producer/definition.py` meets the form, the old path gives the same shapes, and the checks return 0.

## notes

none

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
