# Sprint 007 — the Producer shapes move beside Producer

```yaml
---
id: 007
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: fold. Written against substrate `2f3fb7fc`.

## scope

Move `ProducerShape`, `ProducerFactory` and `EmbeddedShape` from `src/substrate/_support/contracts.py` into `src/substrate/producer/definition.py`; `contracts.py` imports them back and states its exports in `__all__`. The property to check: each of the three names is one object whether read from `substrate.producer.definition` or from `substrate._support.contracts`.

## prerequisites

- none

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/_support/contracts.py` (50 lines)
- `src/substrate/producer/definition.py` (49 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Both Protocols stay `@runtime_checkable`; `isinstance(p, EmbeddedShape)` in `src/substrate/topology/definition.py` gives the same answer.
- `ViewShape` and `TriggerContext` stay in `contracts.py`, untouched.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/producer/definition.py`
- `src/substrate/_support/contracts.py`

### Steps

1. In `src/substrate/producer/definition.py`, change three import lines.

   Old (lines 8, 11, 13):

```python
from collections.abc import AsyncIterator, Callable
```
```python
from typing import Any, Protocol, TYPE_CHECKING
```
```python
from .._support.names import ProducerKind, kebab
```

   New:

```python
from collections.abc import AsyncIterable, AsyncIterator, Callable
```
```python
from typing import Any, Protocol, TYPE_CHECKING, runtime_checkable
```
```python
from .._support.names import ProducerKind, kebab
from ..event import Event
```

2. At the end of `src/substrate/producer/definition.py`, after the `kind` property of `Producer`, add two blank lines and:

```python
@runtime_checkable
class ProducerShape(Protocol):
    def __call__(self, input: Any) -> AsyncIterable[Event]: ...


ProducerFactory = Callable[[], ProducerShape]


@runtime_checkable
class EmbeddedShape(Protocol):
    @property
    def export_map(self) -> dict[str, str]: ...

    def start(self) -> ProducerShape: ...
```

3. In `src/substrate/_support/contracts.py`, delete lines 21–34: from the `@runtime_checkable` above `class ProducerShape` through `def start(self) -> ProducerShape: ...`, and the two blank lines that follow, so that the `@runtime_checkable` above `class ViewShape` follows the imports after two blank lines.
4. In the same file, replace the import block.

   Old (lines 14–18):

```python
from collections.abc import AsyncIterable, Callable, Mapping
from dataclasses import dataclass
from typing import Any, Protocol, runtime_checkable

from ..event import Event, Subscription
```

   New:

```python
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any, Protocol, runtime_checkable

from ..event import Event, Subscription
from ..producer.definition import EmbeddedShape, ProducerFactory, ProducerShape
```

5. At the end of `src/substrate/_support/contracts.py`, after `class TriggerContext`, add two blank lines and:

```python
__all__ = ["EmbeddedShape", "ProducerFactory", "ProducerShape", "TriggerContext", "ViewShape"]
```

6. `uv run --locked --extra dev --python 3.12 ruff format src/substrate/producer/definition.py src/substrate/_support/contracts.py`.

### Content assertions

- `grep -c '^class ProducerShape(Protocol):$' src/substrate/producer/definition.py` prints `1`.
- `grep -c '^class EmbeddedShape(Protocol):$' src/substrate/producer/definition.py` prints `1`.
- `grep -c '^ProducerFactory = Callable\[\[\], ProducerShape\]$' src/substrate/producer/definition.py` prints `1`.
- `sh -c "! grep -qE '^class (ProducerShape|EmbeddedShape)|^ProducerFactory' src/substrate/_support/contracts.py"` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate._support.contracts as o, substrate.producer.definition as n; assert all(getattr(o, k) is getattr(n, k) for k in ('ProducerShape', 'ProducerFactory', 'EmbeddedShape')); assert sorted(o.__all__) == ['EmbeddedShape', 'ProducerFactory', 'ProducerShape', 'TriggerContext', 'ViewShape']"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/producer/definition.py src/substrate/_support/contracts.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/producer/definition.py src/substrate/_support/contracts.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/producer/definition.py src/substrate/_support/contracts.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_producer_runs_from_declaration.py tests/kernel/test_to_registration.py tests/kernel/test_typed_topology.py tests/library/test_composition.py -q`

## observation contract

- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

The three Producer shapes are defined in `producer/definition.py`, `contracts.py` re-exports them through `__all__`, and every command above returns 0.

## notes

- Inventory instance N7, first of three (sprints 008 and 009 take `ViewShape` and `TriggerContext`).
- `__all__` is added now because `mypy --strict` does not treat a plain `from x import Y` as an export, and `topology/definition.py:13`, `topology/registration.py:27` and `tests/kernel/test_producer_runs_from_declaration.py` import these names from `contracts`.
- `producer/definition.py` gains one import, `..event`, a module that imports nothing from the package. `substrate._support` and `substrate.producer.definition` share the bottom layer of the import contract.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
