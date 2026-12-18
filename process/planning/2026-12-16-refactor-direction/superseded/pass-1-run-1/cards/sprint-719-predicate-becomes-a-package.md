# Sprint 719 — `predicate.py` becomes the package `predicate/`

```yaml
---
id: 719
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: move. Written against substrate `61e620a5`.

## scope

Move `src/substrate/predicate.py` with `git mv` to `src/substrate/predicate/_predicate.py`, its three relative imports gaining a dot and its `__all__` moving out, and add `src/substrate/predicate/__init__.py`, which imports `Predicate` and `completed` from `._predicate` and lists them in `__all__`. The property to check: `substrate.predicate` is a package, its `__all__` is `["Predicate", "completed"]`, both are the objects `substrate.predicate._predicate` defines, and `tests/kernel/test_typed_topology.py::test_trigger_import_orders_and_exports` passes in all four cases.

## prerequisites

- none (substrate `61e620a5`). The card holds whether or not cards 715–718 have run: it names `substrate.trigger` and `substrate.event` only by module path.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/predicate.py`

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- `src/substrate/predicate.py`

### Invariants

- `process/signals/current.json` is not modified.
- Only the three import lines and the `__all__` line change in the moved file; the NOTE comment, the alias and `completed` are carried unchanged.
- `pyproject.toml` is not changed: its contracts name `substrate.predicate`, which import-linter reads as the package and every module under it.

## artifact contract

### Files created

- `src/substrate/predicate/__init__.py`

### Files modified

- `src/substrate/predicate.py` (moved to `src/substrate/predicate/_predicate.py`)

### Steps

1. `mkdir src/substrate/predicate`
2. `git mv src/substrate/predicate.py src/substrate/predicate/_predicate.py`
3. In `src/substrate/predicate/_predicate.py`, lines 10–14:

   Old:

```python
from .event import PRODUCER_COMPLETED
from .trigger import Ctx

if TYPE_CHECKING:
    from .producer import Producer
```

   New:

```python
from ..event import PRODUCER_COMPLETED
from ..trigger import Ctx

if TYPE_CHECKING:
    from ..producer import Producer
```

4. In the same file, the end of the file:

   Old:

```python
    return when


__all__ = ["Predicate", "completed"]
```

   New:

```python
    return when
```

5. Create `src/substrate/predicate/__init__.py` with exactly this text:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The Predicate part: its public names, from the private modules beside this file."""

from ._predicate import Predicate, completed

__all__ = ["Predicate", "completed"]
```

### Content assertions

- `test ! -e src/substrate/predicate.py` returns 0.
- `sh -c "! grep -qE '^__all__|from \.[a-z]' src/substrate/predicate/_predicate.py"` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate, substrate.predicate as p, substrate.predicate._predicate as b, substrate.trigger as t; assert hasattr(p, '__path__'); assert p.__all__ == ['Predicate', 'completed']; assert p.Predicate is b.Predicate is substrate.Predicate is t.Predicate; assert p.completed is b.completed is substrate.completed"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/predicate/__init__.py src/substrate/predicate/_predicate.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/predicate/__init__.py src/substrate/predicate/_predicate.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/predicate/__init__.py src/substrate/predicate/_predicate.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests research/tests --collect-only -q`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel tests/library tests/topology tests/test_public_api.py -q`

## observation contract

- `uv run --locked --extra dev --python 3.12 python -m pytest "tests/kernel/test_typed_topology.py::test_trigger_import_orders_and_exports" -q` returns 0 with 4 passed, including the two cases that import `substrate.predicate` first.
- No record changes by design. Conformance and the run records run at the pass close (checklist G).

## done criteria

`substrate.predicate` is a package stating its two names, the code sits in `predicate/_predicate.py` with its history, and every command above returns 0.

## notes

- Deck `DECK-layout-parts.md`, part Predicate. Card 720 copies `completed` to `predicate/_completed.py`; card 721 removes the copy.
- Numbered after the Trigger cards because `predicate` imports `trigger` (leaves first by the import graph, checklist A5); the two chains touch no common file.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
