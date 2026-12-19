---
id: 070
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 070 — `ProducerShape` and `EmbeddedShape` go

## scope

`producer/definition.py` drops `ProducerShape` and `EmbeddedShape`, which nothing reads any more, and keeps the old path of `Body`, `Producer`, `ProducerKind` and `ProducerFactory`. The face of `producer/` drops the two names, takes its own from `producer/producer.py`, and gains `Budget`, `Cap`, `EmbeddedRunFailedError` and `InnerRootRequiredError`.

## prerequisites

- 061 (changes `producer/definition.py`)
- 062 (renames the errors)
- 068, 069 (remove the last uses of the two shapes, and move `Budget` and `Cap`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/PLAN-2026-12-16-refactor-direction-r4.md`, pass 3, the row of the three shapes
- `src/substrate/producer/definition.py`
- `src/substrate/producer/__init__.py`
- `src/substrate/producer/producer.py`
- `src/substrate/producer/exceptions.py`
- `tests/producer/test_producer_runs_from_declaration.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Every name of the face but the two shapes stays.
- `from substrate.producer.definition import Body, Producer, ProducerFactory, ProducerKind` keeps working.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/producer/definition.py`
- `src/substrate/producer/__init__.py`

### Edits

**`src/substrate/producer/definition.py`**, lines 3–27 as card 061 leaves the file, the rest of the file. Old:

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

New:

```python
"""The old path of `producer/producer.py`, deprecated and kept for the modules that import it."""

from collections.abc import Callable
from typing import Any

from .producer import Body, Producer, ProducerKind

ProducerFactory = Callable[[], Body[Any, Any]]

__all__ = ["Body", "Producer", "ProducerFactory", "ProducerKind"]
```

**`src/substrate/producer/__init__.py`**, lines 3–22, the rest of the file. Old:

```python
"""The Producer part: the declaration, its body types, and the shapes the runtime drives."""

from .definition import (
    Body,
    EmbeddedShape,
    Producer,
    ProducerKind,
    ProducerShape,
)
from .exceptions import EmbeddedRunFailed, InnerRootRequired

__all__ = [
    "Producer",
    "Body",
    "EmbeddedShape",
    "ProducerKind",
    "ProducerShape",
    "EmbeddedRunFailed",
    "InnerRootRequired",
]
```

New:

```python
"""The Producer part: the declaration, its body, its Budget, and its errors."""

from .exceptions import (
    EmbeddedRunFailed,
    EmbeddedRunFailedError,
    InnerRootRequired,
    InnerRootRequiredError,
)
from .producer import Body, Budget, Cap, Producer, ProducerKind

__all__ = [
    "Producer",
    "Body",
    "Budget",
    "Cap",
    "ProducerKind",
    "EmbeddedRunFailed",
    "EmbeddedRunFailedError",
    "InnerRootRequired",
    "InnerRootRequiredError",
]
```

### Content assertions

- `sh -c '! git grep -nE "ProducerShape|EmbeddedShape" -- src tests research scripts'`
- `uv run --locked --extra dev --python 3.12 python -c "from substrate.producer import producer as m; raise SystemExit(m.__name__ != 'substrate.producer.producer')"`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/producer/definition.py src/substrate/producer/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/producer/definition.py src/substrate/producer/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/producer tests/topology tests/test_structure.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 5: the face states the part's public names, and the module `producer` stays reachable under its own name.
- 11: two types nobody uses are deleted.

## done criteria

No file names `ProducerShape` or `EmbeddedShape`, and the face comes from `producer/producer.py`.

## notes

`ProducerFactory` was written on `ProducerShape` and is now written on `Body`, the type of what `Producer.state` returns. Only `test_producer_factory_alias_is_public` uses it; no card removes a test (C12), so the alias stays on the old path and goes with it in pass 6.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
