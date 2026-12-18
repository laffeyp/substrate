# Sprint 716 — `Ctx` and `TriggerContext` move to `trigger/_context.py`

```yaml
---
id: 716
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: move (first half: copy and point the package at the copy). Written against substrate `61e620a5` as card 715 leaves it.

## scope

Create `src/substrate/trigger/_context.py` holding `Ctx`, with its NOTE comment, and `TriggerContext`, copied from `src/substrate/trigger/_trigger.py`, and change `src/substrate/trigger/__init__.py` to import those two names from `._context`. Card 718 removes the copies left in `_trigger.py`. The property to check: `substrate.trigger.Ctx` and `substrate.trigger.TriggerContext` are the classes defined in `substrate.trigger._context`, `substrate.predicate.Predicate` is built on that `Ctx`, and `__all__` is unchanged.

## prerequisites

- 715 (`trigger/__init__.py` and `trigger/_trigger.py` exist)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/trigger/__init__.py`
- `src/substrate/trigger/_trigger.py`

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- `src/substrate/trigger/__init__.py`
- `src/substrate/trigger/_trigger.py`

### Invariants

- `process/signals/current.json` is not modified.
- `src/substrate/trigger/_trigger.py` is not modified by this card.
- Both classes and the NOTE comment are carried character for character.
- `_context.py` imports neither `substrate.predicate` nor `substrate.route` nor `substrate.view` at module level outside `if TYPE_CHECKING:`.

## artifact contract

### Files created

- `src/substrate/trigger/_context.py`

### Files modified

- `src/substrate/trigger/__init__.py`

### Steps

1. Create `src/substrate/trigger/_context.py` with exactly this text:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The trigger context: what a Trigger's predicate and input read, typed and raw."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any, overload

import msgspec

from ..event import Event, ProducerRef

if TYPE_CHECKING:
    from ..route import Slot
    from ..view import View, ViewShape


# NOTE: what is this? Ctx, no abreviations allowed? ctx for WHAT? This file is called trigger.py.
class Ctx[E]:
    def __init__(self, raw: Any, on: type[E]) -> None:
        self._raw = raw
        self._on = on

    @property
    def event(self) -> E:
        return msgspec.convert(self._raw.event.payload, self._on)

    @property
    def seq(self) -> int:
        return int(self._raw.event.seq)

    @property
    def producer(self) -> ProducerRef | None:
        p = self._raw.event.producer
        return p if p is None else p

    @overload
    def __getitem__[T](self, key: "View[T]") -> T: ...

    @overload
    def __getitem__[S](self, key: "Slot[S]") -> S | None: ...

    def __getitem__(self, key: Any) -> Any:
        from ..route import Slot

        if isinstance(key, Slot):
            raw = self._raw.staged.get(key.wire_name)
            return None if raw is None else key.decode(raw)
        return key.decode(self._raw.views[key.wire_name].value())


@dataclass(frozen=True)
class TriggerContext:
    event: Event
    views: Mapping[str, ViewShape]
    staged: Mapping[str, Any]
```

2. In `src/substrate/trigger/__init__.py`:

   Old:

```python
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
```

   New:

```python
from ._context import Ctx, TriggerContext as TriggerContext
from ._trigger import (
    Cooldown,
    FiringPolicy,
    Logical,
    Once,
    PerEvent,
    PerKey,
    Trigger,
    TriggerId as TriggerId,
    WallClock,
    WhileTrue,
    always as always,
)
```

### Content assertions

- `test -f src/substrate/trigger/_context.py` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import typing, substrate, substrate.trigger as t, substrate.trigger._context as c, substrate.predicate as p, substrate.topology.registration as r; assert t.Ctx is c.Ctx is substrate.Ctx; assert t.TriggerContext is c.TriggerContext is r.TriggerContext; assert typing.get_origin(typing.get_args(p.Predicate.__value__)[0]) is c.Ctx; assert len(t.__all__) == 11"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/trigger/__init__.py src/substrate/trigger/_context.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/trigger/__init__.py src/substrate/trigger/_context.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/trigger/__init__.py src/substrate/trigger/_context.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests research/tests --collect-only -q`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel tests/library tests/topology tests/test_public_api.py -q`

## observation contract

- `uv run --locked --extra dev --python 3.12 python -m pytest "tests/kernel/test_typed_topology.py::test_trigger_import_orders_and_exports" -q` returns 0 with 4 passed (it checks that `Predicate`'s argument type is `substrate.trigger.Ctx`).
- No record changes by design. Conformance and the run records run at the pass close (checklist G).

## done criteria

The trigger context lives in `trigger/_context.py`, the package serves it from there, and every command above returns 0.

## notes

- Deck `DECK-layout-parts.md`, part Trigger, concern "context"; Settled 3. The brief named `trigger/_context.py` as an example; it is used as given.
- The NOTE comment's last sentence names `trigger.py`; the comment is the Architect's and moves word for word (direction 7: a card moves comments like any other line; it does not rewrite them).
- `predicate/_predicate.py` (card 719) imports `Ctx` through `substrate.trigger`, so the Predicate alias is built on this copy.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
