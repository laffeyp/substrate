# Sprint 705 — `Slot` moves to `route/_slot.py`

```yaml
---
id: 705
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: move (first half: copy and point the package at the copy). Written against substrate `61e620a5` as card 704 leaves it.

## scope

Create `src/substrate/route/_slot.py` holding `Slot`, copied from `src/substrate/route/_route.py`, and change `src/substrate/route/__init__.py` to import `Slot` from `._slot`. Card 706 removes the copy left in `_route.py`. The property to check: `substrate.route.Slot` is the class defined in `substrate.route._slot`, and `__all__` is unchanged.

## prerequisites

- 704 (`route/__init__.py` and `route/_route.py` exist)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/route/__init__.py`
- `src/substrate/route/_route.py`

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- `src/substrate/route/__init__.py`
- `src/substrate/route/_route.py`

### Invariants

- `process/signals/current.json` is not modified.
- `src/substrate/route/_route.py` is not modified by this card.
- The class body of `Slot` is carried character for character.

## artifact contract

### Files created

- `src/substrate/route/_slot.py`

### Files modified

- `src/substrate/route/__init__.py`

### Steps

1. Create `src/substrate/route/_slot.py` with exactly this text:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Slot: the named place where a Route stages a value for a Trigger to read."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import msgspec

from ..names import kebab


@dataclass(frozen=True)
class Slot[S]:
    of: type[S]
    name: str = ""
    namespace: str | None = None

    @property
    def wire_name(self) -> str:
        base = self.name or kebab(getattr(self.of, "__name__", str(self.of)))
        return base if self.namespace is None else f"{self.namespace}-{base}"

    def decode(self, raw: Any) -> S:
        return msgspec.convert(raw, self.of)
```

2. In `src/substrate/route/__init__.py`:

   Old:

```python
from ._route import Route, RouteId, Slot
```

   New:

```python
from ._route import Route, RouteId
from ._slot import Slot
```

### Content assertions

- `test -f src/substrate/route/_slot.py` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate, substrate.route as r, substrate.route._slot as s; assert r.Slot is s.Slot is substrate.Slot; assert r.__all__ == ['RouteId', 'Slot', 'Route']; assert r.Slot(int, namespace='n').wire_name == 'n-int'"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/route/__init__.py src/substrate/route/_slot.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/route/__init__.py src/substrate/route/_slot.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/route/__init__.py src/substrate/route/_slot.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests research/tests --collect-only -q`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel tests/library tests/topology tests/test_public_api.py -q`

## observation contract

- No record changes by design. Conformance and the run records run at the pass close (checklist G).

## done criteria

`Slot` lives in `route/_slot.py`, the package serves it from there, and every command above returns 0.

## notes

- Deck `DECK-layout-parts.md`, part Route, concern "Slot". Fowler's *Move Function* mechanics, as in card 701 (deck, Settled 3).
- Between this card and card 706, `Route.into` in `_route.py` is annotated with the old copy; annotations are strings under `from __future__ import annotations` and no code compares the class, so nothing reads the difference. Every `isinstance(key, Slot)` check (`trigger.py` `Ctx.__getitem__`) imports `Slot` through `substrate.route`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
