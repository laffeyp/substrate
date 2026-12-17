# Sprint 008 — `ViewShape` moves beside View

```yaml
---
id: 008
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: fold. Written against substrate `2f3fb7fc` as sprint 007 leaves it.

## scope

Move the Protocol `ViewShape` from `src/substrate/_support/contracts.py` into `src/substrate/view/definition.py`; `contracts.py` imports it back. The property to check: `substrate._support.contracts.ViewShape is substrate.view.definition.ViewShape`.

## prerequisites

- 007 (`contracts.py` has its `__all__` and its new import block)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/_support/contracts.py`
- `src/substrate/view/definition.py` (25 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- `ViewShape` stays `@runtime_checkable` with the same two attributes and two methods.
- NOTE 9, the two comment lines above `class View` in `view/definition.py`, stays word for word where it is.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/view/definition.py`
- `src/substrate/_support/contracts.py`

### Steps

1. In `src/substrate/view/definition.py`, change two import lines.

   Old (lines 9 and 11):

```python
from typing import Any
```
```python
from .._support.names import ViewName
```

   New:

```python
from typing import Any, Protocol, runtime_checkable
```
```python
from .._support.names import ViewName
from ..event import Event, Subscription
```

2. At the end of `src/substrate/view/definition.py`, after the `wire_name` property of `View`, add two blank lines and:

```python
@runtime_checkable
class ViewShape(Protocol):
    subscription: Subscription
    deterministic: bool

    def update(self, event: Event) -> None: ...
    def value(self) -> Any: ...
```

3. In `src/substrate/_support/contracts.py`, delete the same seven lines (from `@runtime_checkable` through `def value(self) -> Any: ...`) and the two blank lines after them, so that `@dataclass(frozen=True)` above `class TriggerContext` follows the imports after two blank lines.
4. In the same file, replace the import block.

   Old:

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

5. `uv run --locked --extra dev --python 3.12 ruff format src/substrate/view/definition.py src/substrate/_support/contracts.py`.

### Content assertions

- `grep -c '^class ViewShape(Protocol):$' src/substrate/view/definition.py` prints `1`.
- `grep -c '# NOTE:' src/substrate/view/definition.py` prints `1`.
- `sh -c "! grep -q '^class ViewShape' src/substrate/_support/contracts.py"` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate._support.contracts as o, substrate.view.definition as n; from substrate.view.standard import KindCount; assert o.ViewShape is n.ViewShape and isinstance(KindCount('X'), n.ViewShape)"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/view/definition.py src/substrate/_support/contracts.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/view/definition.py src/substrate/_support/contracts.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/view/definition.py src/substrate/_support/contracts.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_typed_topology.py tests/kernel/test_to_registration.py tests/kernel/test_resume.py tests/library/test_joins.py -q`

## observation contract

- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

`ViewShape` is defined in `view/definition.py`, `contracts.py` re-exports it, and every command above returns 0.

## notes

- Inventory instance N7, second of three.
- `view/definition.py` gains one import, `..event`, which imports nothing from the package. `substrate.view.definition` is in the bottom layer of the import contract with `substrate._support` and `substrate.event`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
