# Sprint 713 — the standard Views move to `view/_standard_views.py`

```yaml
---
id: 713
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: move (first half: copy and point the package at the copy). Written against substrate `61e620a5` as cards 711 and 712 leave it.

## scope

Create `src/substrate/view/_standard_views.py` holding `BufferView`, `KindBuffer`, `KindCount`, `PerKindLatest`, `StartedCompletedCounts` and `kind_buffer`, copied from `src/substrate/view/_view.py` lines 52–145, and change `src/substrate/view/__init__.py` to import those six names from `._standard_views`. Card 714 removes the copies left in `_view.py`. The property to check: the six names in `substrate.view` are the objects `substrate.view._standard_views` defines, and `__all__` is unchanged.

## prerequisites

- 711 (`view/_view.py` exists)
- 712 (`view/__init__.py` reads as that card leaves it)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/view/__init__.py`
- `src/substrate/view/_view.py`

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- `src/substrate/view/__init__.py`
- `src/substrate/view/_view.py`

### Invariants

- `process/signals/current.json` is not modified.
- `src/substrate/view/_view.py` is not modified by this card.
- The five classes and `kind_buffer`, with its `type: ignore[valid-type]`, are carried character for character.

## artifact contract

### Files created

- `src/substrate/view/_standard_views.py`

### Files modified

- `src/substrate/view/__init__.py`

### Steps

1. Create `src/substrate/view/_standard_views.py` with exactly this text:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The standard Views: buffers and counts by kind or producer, and kind_buffer."""

from __future__ import annotations

from enum import StrEnum
from types import MappingProxyType
from typing import Any

import msgspec

from ..names import kebab
from ..event import (
    PRODUCER_CANCELLED,
    PRODUCER_COMPLETED,
    PRODUCER_FAILED,
    PRODUCER_STARTED,
    Event,
    Subscription,
)
from ._view import View, ViewName


class BufferView:
    deterministic = True

    def __init__(self, producer: str) -> None:
        self.subscription = Subscription(producers=frozenset({producer}))
        self._items: list[Any] = []

    def update(self, event: Event) -> None:
        self._items.append(event.payload)

    def value(self) -> list[Any]:
        return list(self._items)


class KindBuffer:
    deterministic = True

    def __init__(self, kind: str) -> None:
        self.subscription = Subscription(kinds=frozenset({kind}))
        self._items: list[Any] = []

    def update(self, event: Event) -> None:
        self._items.append(event.payload)

    def value(self) -> list[Any]:
        return list(self._items)


class KindCount:
    deterministic = True

    def __init__(self, kind: str) -> None:
        self.subscription = Subscription(kinds=frozenset({kind}))
        self._n = 0

    def update(self, event: Event) -> None:
        self._n += 1

    def value(self) -> int:
        return self._n


class PerKindLatest:
    deterministic = True

    def __init__(self, kind: str) -> None:
        self.subscription = Subscription(kinds=frozenset({kind}))
        self._latest: Any = None

    def update(self, event: Event) -> None:
        self._latest = event.payload

    def value(self) -> Any:
        return self._latest


class StartedCompletedCounts:
    deterministic = True

    def __init__(self) -> None:
        self.subscription = Subscription(
            kinds=frozenset(
                {
                    PRODUCER_STARTED,
                    PRODUCER_COMPLETED,
                    PRODUCER_FAILED,
                    PRODUCER_CANCELLED,
                }
            )
        )
        self._started: dict[str, int] = {}
        self._ended: dict[str, int] = {}

    def update(self, event: Event) -> None:
        payload = event.payload if isinstance(event.payload, dict) else {}
        ref = payload.get("producer")
        kind = ref.get("kind") if isinstance(ref, dict) else None
        if kind is None:
            return
        bucket = self._started if event.kind == PRODUCER_STARTED else self._ended
        bucket[kind] = bucket.get(kind, 0) + 1

    def value(self) -> Any:
        return MappingProxyType({"started": dict(self._started), "ended": dict(self._ended)})


def kind_buffer[E: msgspec.Struct](of: type[E], name: StrEnum | None = None) -> View[tuple[E, ...]]:
    nm = ViewName(name.value if name is not None else f"kind-buffer-{kebab(of.__name__)}")
    return View(
        nm,
        lambda: KindBuffer(of.__name__),
        lambda raw: msgspec.convert(raw, tuple[of, ...]),  # type: ignore[valid-type]
    )
```

2. In `src/substrate/view/__init__.py`:

   Old:

```python
from ._view import (
    BufferView,
    KindBuffer,
    KindCount,
    PerKindLatest,
    StartedCompletedCounts,
    View,
    ViewName as ViewName,
    kind_buffer,
)
```

   New:

```python
from ._standard_views import (
    BufferView,
    KindBuffer,
    KindCount,
    PerKindLatest,
    StartedCompletedCounts,
    kind_buffer,
)
from ._view import View, ViewName as ViewName
```

### Content assertions

- `test -f src/substrate/view/_standard_views.py` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate, substrate.view as v, substrate.view._standard_views as s, substrate.view._view as b; names = ['BufferView', 'KindBuffer', 'KindCount', 'PerKindLatest', 'StartedCompletedCounts', 'kind_buffer']; assert all(getattr(v, n) is getattr(s, n) for n in names); assert substrate.KindBuffer is s.KindBuffer; assert v.View is b.View is s.View; assert type(v.kind_buffer(v.View)) is b.View"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/view/__init__.py src/substrate/view/_standard_views.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/view/__init__.py src/substrate/view/_standard_views.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/view/__init__.py src/substrate/view/_standard_views.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests research/tests --collect-only -q`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel tests/library tests/topology tests/test_public_api.py -q`

## observation contract

- No record changes by design: the View classes and their folds are the same code. Conformance and the run records run at the pass close (checklist G).

## done criteria

The standard Views live in `view/_standard_views.py`, the package serves them from there, and every command above returns 0.

## notes

- Deck `DECK-layout-parts.md`, part View, concern "standard Views"; Settled 3. `_standard_views.py` imports `View` and `ViewName` from `_view.py`; `_view.py` imports nothing from it, so there is no cycle.
- The `kind_buffer(v.View)` call in the assertion passes a class with a `__name__` and builds the declaration only; nothing is decoded.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
