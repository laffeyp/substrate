# Sprint 704 — `route.py` becomes the package `route/`

```yaml
---
id: 704
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: move. Written against substrate `61e620a5`.

## scope

Move `src/substrate/route.py` with `git mv` to `src/substrate/route/_route.py`, its one relative import gaining a dot, and add `src/substrate/route/__init__.py`, which imports `RouteId`, `Slot` and `Route` from `._route` and lists them in `__all__`. The property to check: `substrate.route` is a package, its `__all__` is those three names, and each is the object `substrate.route._route` defines.

## prerequisites

- none (substrate `61e620a5`)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/route.py`

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- `src/substrate/route.py`

### Invariants

- `process/signals/current.json` is not modified.
- Only the import line below changes in the moved file.
- `pyproject.toml` is not changed: its contracts name `substrate.route`, which import-linter reads as the package and every module under it.

## artifact contract

### Files created

- `src/substrate/route/__init__.py`

### Files modified

- `src/substrate/route.py` (moved to `src/substrate/route/_route.py`)

### Steps

1. `mkdir src/substrate/route`
2. `git mv src/substrate/route.py src/substrate/route/_route.py`
3. In `src/substrate/route/_route.py`, line 13:

   Old:

```python
from .names import kebab
```

   New:

```python
from ..names import kebab
```

4. Create `src/substrate/route/__init__.py` with exactly this text:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The Route part: its public names, from the private modules beside this file."""

from ._route import Route, RouteId, Slot

__all__ = ["RouteId", "Slot", "Route"]
```

### Content assertions

- `test ! -e src/substrate/route.py` returns 0.
- `grep -c '^from \.\.names import kebab$' src/substrate/route/_route.py` prints `1`.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate, substrate.route as r, substrate.route._route as b; assert hasattr(r, '__path__'); assert r.__all__ == ['RouteId', 'Slot', 'Route']; assert all(getattr(r, n) is getattr(b, n) for n in r.__all__); assert substrate.Route is b.Route and substrate.Slot is b.Slot"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/route/__init__.py src/substrate/route/_route.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/route/__init__.py src/substrate/route/_route.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/route/__init__.py src/substrate/route/_route.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests research/tests --collect-only -q`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel tests/library tests/topology tests/test_public_api.py -q`

## observation contract

- No record changes by design. Conformance and the run records run at the pass close (checklist G).

## done criteria

`substrate.route` is a package stating its three names, the code sits in `route/_route.py` with its history, and every command above returns 0.

## notes

- Deck `DECK-layout-parts.md`, part Route. `route.py` had no `__all__`; its export was every public name it defined: `RouteId`, `Slot`, `Route` (deck, Settled 2).
- Card 705 copies `Slot` to `route/_slot.py`; card 706 removes the copy from `_route.py`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
