# Sprint 701 — `Subscription` moves to `event/_subscription.py`

```yaml
---
id: 701
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: move (first half: copy and point the package at the copy). Written against substrate `61e620a5` as card 700 leaves it.

## scope

Create `src/substrate/event/_subscription.py` holding `Subscription`, copied from `src/substrate/event/_event.py` with its NOTE comment, and change `src/substrate/event/__init__.py` to import `Subscription` from `._subscription`. The copy left in `_event.py` is removed by card 703. The property to check: `substrate.event.Subscription` is the class defined in `substrate.event._subscription`, and `__all__` is unchanged.

## prerequisites

- 700 (`event/__init__.py` and `event/_event.py` exist)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/event/__init__.py`
- `src/substrate/event/_event.py`

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- `src/substrate/event/__init__.py`
- `src/substrate/event/_event.py`

### Invariants

- `process/signals/current.json` is not modified.
- `src/substrate/event/_event.py` is not modified by this card.
- The class body and the NOTE comment are carried character for character.
- `__all__` in `event/__init__.py` is not changed.

## artifact contract

### Files created

- `src/substrate/event/_subscription.py`

### Files modified

- `src/substrate/event/__init__.py`

### Steps

1. Create `src/substrate/event/_subscription.py` with exactly this text:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Subscription: the event kinds and producers a View, Trigger or Route receives."""

from __future__ import annotations

from msgspec import Struct

from ._event import Event


# NOTE: It is not yet clear what this abstraction is for... there is not concept of "subscription"
# in the Topology design... this may be a stray concept we need to clean up eventually.
class Subscription(Struct, frozen=True):
    kinds: frozenset[str] = frozenset()
    producers: frozenset[str] = frozenset()

    def is_empty(self) -> bool:
        return not self.kinds and not self.producers

    def matches(self, event: Event) -> bool:
        if event.kind in self.kinds:
            return True
        p = event.producer
        return p is not None and (p.kind in self.producers or p.instance in self.producers)
```

2. In `src/substrate/event/__init__.py`:

   Old:

```python
    RunStatus,
    Subscription,
    build_envelope,
    is_reserved,
)
```

   New:

```python
    RunStatus,
    build_envelope,
    is_reserved,
)
from ._subscription import Subscription
```

### Content assertions

- `test -f src/substrate/event/_subscription.py` returns 0.
- `grep -c '^from ._subscription import Subscription$' src/substrate/event/__init__.py` prints `1`.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate, substrate.event as e, substrate.event._subscription as s; assert e.Subscription is s.Subscription is substrate.Subscription; assert len(e.__all__) == 27 and 'Subscription' in e.__all__; assert e.Subscription(kinds=frozenset({'k'})).matches(e.Event(seq=0, kind='k', schema='', producer=None, t=0.0, payload=None))"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/event/__init__.py src/substrate/event/_subscription.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/event/__init__.py src/substrate/event/_subscription.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/event/__init__.py src/substrate/event/_subscription.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests research/tests --collect-only -q`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel tests/library tests/topology tests/test_public_api.py -q`

## observation contract

- No record changes by design. Conformance, the run records and the full suite run at the pass close (checklist G).

## done criteria

`Subscription` lives in `event/_subscription.py`, the package serves it from there, and every command above returns 0.

## notes

- Deck `DECK-layout-parts.md`, part Event, concern "Subscription". Fowler's *Move Function* mechanics: copy to the target, point the callers at it, remove the source (card 703). The body cannot re-export the new module's class, because `_subscription.py` imports `Event` from `_event.py` and the import would be circular (deck, Settled 3).
- Between this card and card 703 `_event.py` still defines its own `Subscription`; nothing imports it from there, since every importer goes through `substrate.event`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
