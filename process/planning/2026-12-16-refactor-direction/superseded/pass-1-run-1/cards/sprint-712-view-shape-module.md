# Sprint 712 — `ViewShape` moves to `view/_view_shape.py`

```yaml
---
id: 712
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: move (first half: copy and point the package at the copy). Written against substrate `61e620a5` as card 711 leaves it.

## scope

Create `src/substrate/view/_view_shape.py` holding `ViewShape`, copied from `src/substrate/view/_view.py`, and change `src/substrate/view/__init__.py` to import `ViewShape` from `._view_shape`. Card 714 removes the copy left in `_view.py`. The property to check: `substrate.view.ViewShape` is the Protocol defined in `substrate.view._view_shape`, and `__all__` is unchanged.

## prerequisites

- 711 (`view/__init__.py` and `view/_view.py` exist)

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
- The Protocol is carried character for character.

## artifact contract

### Files created

- `src/substrate/view/_view_shape.py`

### Files modified

- `src/substrate/view/__init__.py`

### Steps

1. Create `src/substrate/view/_view_shape.py` with exactly this text:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""ViewShape: the running object a View makes, with its subscription, update and value."""

from __future__ import annotations

from typing import Any, Protocol, runtime_checkable

from ..event import Event, Subscription


@runtime_checkable
class ViewShape(Protocol):
    subscription: Subscription
    deterministic: bool

    def update(self, event: Event) -> None: ...
    def value(self) -> Any: ...
```

2. In `src/substrate/view/__init__.py`:

   Old:

```python
    ViewName as ViewName,
    ViewShape as ViewShape,
    kind_buffer,
)
```

   New:

```python
    ViewName as ViewName,
    kind_buffer,
)
from ._view_shape import ViewShape as ViewShape
```

### Content assertions

- `test -f src/substrate/view/_view_shape.py` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.view as v, substrate.view._view_shape as s, substrate.topology.registration as r; assert v.ViewShape is s.ViewShape is r.ViewShape; assert isinstance(v.KindCount('k'), v.ViewShape); assert len(v.__all__) == 7"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/view/__init__.py src/substrate/view/_view_shape.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/view/__init__.py src/substrate/view/_view_shape.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/view/__init__.py src/substrate/view/_view_shape.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests research/tests --collect-only -q`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel tests/library tests/topology tests/test_public_api.py -q`

## observation contract

- No record changes by design. Conformance and the run records run at the pass close (checklist G).

## done criteria

`ViewShape` lives in `view/_view_shape.py`, the package serves it from there, and every command above returns 0.

## notes

- Deck `DECK-layout-parts.md`, part View, concern "the shape the runtime drives"; Settled 3.
- `ruff format` keeps the two stub methods on adjacent lines, as in `view.py` today, which passes `ruff format --check` at `61e620a5`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
