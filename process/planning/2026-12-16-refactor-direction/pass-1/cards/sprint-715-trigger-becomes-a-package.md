# Sprint 715 — `trigger.py` becomes the package `trigger/`

```yaml
---
id: 715
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: move. Written against substrate `61e620a5`.

## scope

Move `src/substrate/trigger.py` with `git mv` to `src/substrate/trigger/_trigger.py`, its eight relative imports gaining a dot and its `__all__` and module `__getattr__` moving out, and add `src/substrate/trigger/__init__.py`, which imports the module's public names from `._trigger`, states today's eleven-name `__all__` unchanged, re-exports `TriggerContext`, `TriggerId` and `always` by the redundant-alias form, and holds the module `__getattr__` that serves `Predicate` on first use. The property to check: `substrate.trigger` is a package, its `__all__` is today's eleven names, importing it does not import `substrate.predicate`, and `tests/kernel/test_typed_topology.py::test_trigger_import_orders_and_exports` passes in all four of its cases.

## prerequisites

- none (substrate `61e620a5`)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/trigger.py`
- `tests/kernel/test_typed_topology.py` (lines 38–107, the import-order test this card must keep passing)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- `src/substrate/trigger.py`

### Invariants

- `process/signals/current.json` is not modified.
- In the moved file only the import lines, the `__all__` block and the `__getattr__` function below change; every class and the NOTE comment are carried unchanged.
- Neither file imports `substrate.predicate` at module level outside `if TYPE_CHECKING:`.
- `pyproject.toml` is not changed: its contracts name `substrate.trigger`, which import-linter reads as the package and every module under it.
- `tests/kernel/test_typed_topology.py` is not changed: it names module paths, not file paths.

## artifact contract

### Files created

- `src/substrate/trigger/__init__.py`

### Files modified

- `src/substrate/trigger.py` (moved to `src/substrate/trigger/_trigger.py`)

### Steps

1. `mkdir src/substrate/trigger`
2. `git mv src/substrate/trigger.py src/substrate/trigger/_trigger.py`
3. In `src/substrate/trigger/_trigger.py`, lines 15–37: seven imports gain a dot and `__all__` goes.

   Old:

```python
from .encoding import canonical_bytes
from .names import kebab
from .event import Event, ProducerRef
from .producer import Producer

if TYPE_CHECKING:
    from .predicate import Predicate as Predicate
    from .route import Slot
    from .view import View, ViewShape

__all__ = [
    "Trigger",
    "Ctx",
    "Predicate",
    "Once",
    "PerEvent",
    "PerKey",
    "WhileTrue",
    "Logical",
    "WallClock",
    "Cooldown",
    "FiringPolicy",
]
```

   New:

```python
from ..encoding import canonical_bytes
from ..names import kebab
from ..event import Event, ProducerRef
from ..producer import Producer

if TYPE_CHECKING:
    from ..predicate import Predicate as Predicate
    from ..route import Slot
    from ..view import View, ViewShape
```

4. In the same file, inside `Ctx.__getitem__`:

   Old:

```python
        from .route import Slot
```

   New:

```python
        from ..route import Slot
```

5. In the same file, the end of the file: `__getattr__` moves to the package's `__init__.py` (step 6).

   Old:

```python
        return TriggerId(base if self.namespace is None else f"{self.namespace}-{base}")


def __getattr__(name: str) -> Any:
    if name != "Predicate":
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
    from .predicate import Predicate

    value: Any = Predicate
    globals()[name] = value
    return value
```

   New:

```python
        return TriggerId(base if self.namespace is None else f"{self.namespace}-{base}")
```

6. Create `src/substrate/trigger/__init__.py` with exactly this text:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The Trigger part: its public names, from the private modules beside this file."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from ._trigger import (
    Cooldown,
    Ctx,
    FiringPolicy,
    Logical,
    Once,
    PerEvent,
    PerKey,
    Trigger,
    TriggerContext as TriggerContext,
    TriggerId as TriggerId,
    WallClock,
    WhileTrue,
    always as always,
)

if TYPE_CHECKING:
    from ..predicate import Predicate as Predicate

__all__ = [
    "Trigger",
    "Ctx",
    "Predicate",
    "Once",
    "PerEvent",
    "PerKey",
    "WhileTrue",
    "Logical",
    "WallClock",
    "Cooldown",
    "FiringPolicy",
]


def __getattr__(name: str) -> Any:
    if name != "Predicate":
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
    from ..predicate import Predicate

    value: Any = Predicate
    globals()[name] = value
    return value
```

### Content assertions

- `test ! -e src/substrate/trigger.py` returns 0.
- `sh -c "! grep -qE '^__all__|^def __getattr__|from \.[a-z]' src/substrate/trigger/_trigger.py"` returns 0.
- `grep -c 'from \.\.predicate import Predicate' src/substrate/trigger/__init__.py` prints `2`.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate, substrate.trigger as t, substrate.trigger._trigger as b, substrate.predicate as p; assert hasattr(t, '__path__'); assert t.__all__ == ['Trigger', 'Ctx', 'Predicate', 'Once', 'PerEvent', 'PerKey', 'WhileTrue', 'Logical', 'WallClock', 'Cooldown', 'FiringPolicy']; assert all(getattr(t, n) is getattr(b, n) for n in t.__all__ + ['TriggerContext', 'TriggerId', 'always'] if n != 'Predicate'); assert t.Predicate is p.Predicate"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/trigger/__init__.py src/substrate/trigger/_trigger.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/trigger/__init__.py src/substrate/trigger/_trigger.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/trigger/__init__.py src/substrate/trigger/_trigger.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests research/tests --collect-only -q`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel tests/library tests/topology tests/test_public_api.py -q`

## observation contract

- `uv run --locked --extra dev --python 3.12 python -m pytest "tests/kernel/test_typed_topology.py::test_trigger_import_orders_and_exports" -q` returns 0 with 4 passed: under a bare `substrate` package, importing `substrate.trigger` does not load `substrate.predicate`; `Predicate` resolves on first use and is then in the package's `__dict__`; an unknown name raises `AttributeError`.
- No record changes by design. Conformance and the run records run at the pass close (checklist G).

## done criteria

`substrate.trigger` is a package stating its eleven names and serving `Predicate` lazily, the code sits in `trigger/_trigger.py` with its history, and every command above returns 0.

## notes

- Deck `DECK-layout-parts.md`, part Trigger; Settled 2 and 5. The lazy `Predicate` (PEP 562 module `__getattr__`) belongs to the package's public face, so it moves to `__init__.py`; inside the package `..predicate` is `substrate.predicate`, the same module `.predicate` named from the root before.
- `_trigger.py` keeps its `TYPE_CHECKING` import of `Predicate` for the annotation of `Trigger.when`.
- Importers of the names outside `__all__` (`git grep` at `61e620a5`): `TriggerContext` in `bus.py:26`, `runtime/trigger_firing.py:17`, `topology/join.py:13`, `topology/registration.py:23`; `TriggerId` and `always` are re-exported because the module defined them as public names.
- Cards 716 and 717 copy the context types and the firing policies to their own private modules; card 718 removes the copies.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
