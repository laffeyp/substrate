# Sprint 717 — the firing policies and cooldowns move to `trigger/_firing_policy.py`

```yaml
---
id: 717
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: move (first half: copy and point the package at the copy). Written against substrate `61e620a5` as cards 715 and 716 leave it.

## scope

Create `src/substrate/trigger/_firing_policy.py` holding `Logical`, `WallClock`, `Cooldown`, `Once`, `PerEvent`, `PerKey`, `WhileTrue` and `FiringPolicy`, copied from `src/substrate/trigger/_trigger.py`, and change `src/substrate/trigger/__init__.py` to import those eight names from `._firing_policy`. Card 718 removes the copies left in `_trigger.py`. The property to check: the eight names in `substrate.trigger` are the objects `substrate.trigger._firing_policy` defines, and `__all__` is unchanged.

## prerequisites

- 715 (`trigger/_trigger.py` exists)
- 716 (`trigger/__init__.py` reads as that card leaves it)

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
- The eight definitions are carried character for character.

## artifact contract

### Files created

- `src/substrate/trigger/_firing_policy.py`

### Files modified

- `src/substrate/trigger/__init__.py`

### Steps

1. Create `src/substrate/trigger/_firing_policy.py` with exactly this text:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Firing policies and cooldowns: when a Trigger whose predicate holds may fire."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from msgspec import Struct

from ..encoding import canonical_bytes
from ..event import Event


class Logical(Struct, frozen=True):
    appends: int = 0


class WallClock(Struct, frozen=True):
    seconds: float = 1.0


Cooldown = Logical | WallClock


class Once(Struct, frozen=True):
    def admit(
        self,
        event: Event,
        append_index: int,
        fired: set[int],
        seen: dict[int, set[bytes]],
        idx: int,
    ) -> tuple[bool, Any]:
        if idx in fired:
            return False, None
        fired.add(idx)
        return True, None


class PerEvent:
    def admit(
        self,
        event: Event,
        append_index: int,
        fired: set[int],
        seen: dict[int, set[bytes]],
        idx: int,
    ) -> tuple[bool, Any]:
        return True, None


class PerKey(Struct, frozen=True):
    fn: Callable[[Event], Any]

    def admit(
        self,
        event: Event,
        append_index: int,
        fired: set[int],
        seen: dict[int, set[bytes]],
        idx: int,
    ) -> tuple[bool, Any]:
        key = self.fn(event)
        canonical = canonical_bytes(key)
        seen_keys = seen.get(idx)
        if seen_keys is None:
            seen_keys = set()
            seen[idx] = seen_keys
        if canonical in seen_keys:
            return False, None
        seen_keys.add(canonical)
        return True, key


class WhileTrue:
    def __init__(self, cooldown: Cooldown | None = None) -> None:
        self.cooldown = cooldown or Logical(0)

    def admit(
        self,
        event: Event,
        append_index: int,
        fired: set[int],
        seen: dict[int, set[bytes]],
        idx: int,
    ) -> tuple[bool, Any]:
        return True, None


FiringPolicy = Once | PerEvent | PerKey | WhileTrue
```

2. In `src/substrate/trigger/__init__.py`:

   Old:

```python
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

   New:

```python
from ._firing_policy import (
    Cooldown,
    FiringPolicy,
    Logical,
    Once,
    PerEvent,
    PerKey,
    WallClock,
    WhileTrue,
)
from ._trigger import Trigger, TriggerId as TriggerId, always as always
```

### Content assertions

- `test -f src/substrate/trigger/_firing_policy.py` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate, substrate.trigger as t, substrate.trigger._firing_policy as f; names = ['Logical', 'WallClock', 'Cooldown', 'Once', 'PerEvent', 'PerKey', 'WhileTrue', 'FiringPolicy']; assert all(getattr(t, n) is getattr(f, n) for n in names); assert substrate.Once is f.Once and substrate.WhileTrue is f.WhileTrue; assert type(t.WhileTrue().cooldown) is f.Logical; assert len(t.__all__) == 11"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/trigger/__init__.py src/substrate/trigger/_firing_policy.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/trigger/__init__.py src/substrate/trigger/_firing_policy.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/trigger/__init__.py src/substrate/trigger/_firing_policy.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests research/tests --collect-only -q`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel tests/library tests/topology tests/test_public_api.py -q`

## observation contract

- No record changes by design: the policies' class names, which the run manifest records, are unchanged. Conformance and the run records run at the pass close (checklist G).

## done criteria

The firing policies and cooldowns live in `trigger/_firing_policy.py`, the package serves them from there, and every command above returns 0.

## notes

- Deck `DECK-layout-parts.md`, part Trigger, concern "firing policy"; Settled 3. The brief named `trigger/_firing_policy.py` as an example; it is used as given. The cooldowns sit with the policies because `WhileTrue` takes one.
- Every `isinstance` check against a policy (`runtime/trigger_firing.py`, `topology/`) imports it through `substrate.trigger`, so after this card all reach the copy in `_firing_policy.py`; `Trigger.policy` and `Trigger.cooldown` default to `None` and hold whatever instance the caller passes.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
