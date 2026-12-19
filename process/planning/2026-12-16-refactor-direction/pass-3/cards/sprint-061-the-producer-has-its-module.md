---
id: 061
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 061 — the Producer is in `producer/producer.py`

## scope

`producer/producer.py` is created and holds `ProducerKind`, `Body` and `Producer`, moved unchanged from `producer/definition.py`. The old module imports them from there, so every import of `producer.definition` gives the same objects. `ProducerShape`, `ProducerFactory` and `EmbeddedShape` stay in the old module until nothing uses them.

## prerequisites

- none

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/PLAN-2026-12-16-refactor-direction-r4.md`, "The code inside the files", pass 3
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, the target tree
- `src/substrate/producer/definition.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `substrate.producer.definition.Producer` is `substrate.producer.producer.Producer`.
- The run records do not change.

## artifact contract

### Files created

- `src/substrate/producer/producer.py`

### Files modified

- `src/substrate/producer/definition.py`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, one line of the tree

### Edits

**`src/substrate/producer/producer.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Producer, the declaration of a computation, and the typed body it is declared from."""

from __future__ import annotations

from collections.abc import AsyncIterator, Callable
from dataclasses import dataclass
from enum import StrEnum
from typing import NewType, Protocol, TYPE_CHECKING

from ..utils import kebab

if TYPE_CHECKING:
    from ..topology.registration import Budget

ProducerKind = NewType("ProducerKind", str)


class Body[In, Out](Protocol):
    def __call__(self, input: In, /) -> AsyncIterator[Out]: ...


@dataclass(frozen=True)
class Producer[In, Out]:
    body: Body[In, Out]
    emits: tuple[type[Out], ...]
    key: object = None
    deterministic: bool = False
    name: StrEnum | None = None
    namespace: str | None = None
    state: Callable[[], Body[In, Out]] | None = None
    budget: Budget | None = None
    author_version: str | None = None
    schema_version: int = 1

    @property
    def kind(self) -> ProducerKind:
        if self.name is not None:
            base = self.name.value
        else:
            raw = getattr(self.body, "__name__", type(self.body).__name__)
            base = kebab(raw.lstrip("_"))
            if self.key is not None:
                base = f"{base}-{self.key}"
        return ProducerKind(base if self.namespace is None else f"{self.namespace}-{base}")
```

**`src/substrate/producer/definition.py`**, lines 3–63, the rest of the file. Old:

```python
"""Producer, the body it is declared from, and the shapes the runtime drives it through."""

from __future__ import annotations

from collections.abc import AsyncIterable, AsyncIterator, Callable
from dataclasses import dataclass
from enum import StrEnum
from typing import Any, NewType, Protocol, TYPE_CHECKING, runtime_checkable

from ..event import Event
from ..utils import kebab

if TYPE_CHECKING:
    from ..topology.registration import Budget

ProducerKind = NewType("ProducerKind", str)


class Body[In, Out](Protocol):
    def __call__(self, input: In, /) -> AsyncIterator[Out]: ...


@runtime_checkable
class ProducerShape[In](Protocol):
    def __call__(self, input: In) -> AsyncIterable[Event]: ...


ProducerFactory = Callable[[], ProducerShape[Any]]


@runtime_checkable
class EmbeddedShape(Protocol):
    @property
    def export_map(self) -> dict[str, str]: ...

    def start(self) -> ProducerShape[Any]: ...


@dataclass(frozen=True)
class Producer[In, Out]:
    body: Body[In, Out]
    emits: tuple[type[Out], ...]
    key: object = None
    deterministic: bool = False
    name: StrEnum | None = None
    namespace: str | None = None
    state: Callable[[], Body[In, Out]] | None = None
    budget: Budget | None = None
    author_version: str | None = None
    schema_version: int = 1

    @property
    def kind(self) -> ProducerKind:
        if self.name is not None:
            base = self.name.value
        else:
            raw = getattr(self.body, "__name__", type(self.body).__name__)
            base = kebab(raw.lstrip("_"))
            if self.key is not None:
                base = f"{base}-{self.key}"
        return ProducerKind(base if self.namespace is None else f"{self.namespace}-{base}")
```

New:

```python
"""The old path of `producer/producer.py`, and the shapes the runtime drives a Producer through."""

from __future__ import annotations

from collections.abc import AsyncIterable, Callable
from typing import Any, Protocol, runtime_checkable

from ..event import Event
from .producer import Body as Body, Producer as Producer, ProducerKind as ProducerKind


@runtime_checkable
class ProducerShape[In](Protocol):
    def __call__(self, input: In) -> AsyncIterable[Event]: ...


ProducerFactory = Callable[[], ProducerShape[Any]]


@runtime_checkable
class EmbeddedShape(Protocol):
    @property
    def export_map(self) -> dict[str, str]: ...

    def start(self) -> ProducerShape[Any]: ...
```

**`process/planning/2026-12-16-refactor-direction/FORM-substrate.md`**, lines 47–49 of the target tree. Old:

```
    exceptions.py
    failure.py
  event/
```

New:

```
    exceptions.py
    failure.py
    producer.py
  event/
```

### Content assertions

- `uv run --locked --extra dev --python 3.12 python -c "from substrate.producer import definition as old, producer as new; raise SystemExit(old.Producer is not new.Producer or old.Body is not new.Body or old.ProducerKind is not new.ProducerKind)"`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/producer/producer.py src/substrate/producer/definition.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/producer/producer.py src/substrate/producer/definition.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/producer tests/topology tests/test_structure.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 12: the two old definitions are moved, not written again.
- 17: the module takes the name of what it holds, as `bus/bus.py` does.

## done criteria

`Producer`, `Body` and `ProducerKind` are defined in `producer/producer.py`, and the old path gives the same objects.

## notes

The form's tree changes in the same commit because the commit hook's structure test compares the two; card 002 of pass 2 did the same. The old path goes in pass 6, with the other "old module paths of the parts' central modules".

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two source files and one line of the form, one concept.
