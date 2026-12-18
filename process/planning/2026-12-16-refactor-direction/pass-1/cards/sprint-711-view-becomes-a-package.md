# Sprint 711 — `view.py` becomes the package `view/`

```yaml
---
id: 711
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: move. Written against substrate `61e620a5`.

## scope

Move `src/substrate/view.py` with `git mv` to `src/substrate/view/_view.py`, its two relative imports gaining a dot and its `__all__` moving out, and add `src/substrate/view/__init__.py`, which imports the module's public names from `._view`: the seven of today's `__all__`, listed in `__all__` unchanged, and `ViewName` and `ViewShape`, re-exported by the redundant-alias form. The property to check: `substrate.view` is a package, its `__all__` is today's seven names in today's order, and all nine names are the objects `substrate.view._view` defines.

## prerequisites

- none (substrate `61e620a5`)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/view.py`

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- `src/substrate/view.py`

### Invariants

- `process/signals/current.json` is not modified.
- Only the two import statements and the `__all__` block below change in the moved file.
- `pyproject.toml` is not changed: its contracts name `substrate.view`, which import-linter reads as the package and every module under it.

## artifact contract

### Files created

- `src/substrate/view/__init__.py`

### Files modified

- `src/substrate/view.py` (moved to `src/substrate/view/_view.py`)

### Steps

1. `mkdir src/substrate/view`
2. `git mv src/substrate/view.py src/substrate/view/_view.py`
3. In `src/substrate/view/_view.py`, lines 15–16:

   Old:

```python
from .names import kebab
from .event import (
```

   New:

```python
from ..names import kebab
from ..event import (
```

4. In the same file, the end of the file:

   Old:

```python
        lambda raw: msgspec.convert(raw, tuple[of, ...]),  # type: ignore[valid-type]
    )


__all__ = [
    "View",
    "BufferView",
    "KindBuffer",
    "KindCount",
    "PerKindLatest",
    "StartedCompletedCounts",
    "kind_buffer",
]
```

   New:

```python
        lambda raw: msgspec.convert(raw, tuple[of, ...]),  # type: ignore[valid-type]
    )
```

5. Create `src/substrate/view/__init__.py` with exactly this text:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The View part: its public names, from the private modules beside this file."""

from ._view import (
    BufferView,
    KindBuffer,
    KindCount,
    PerKindLatest,
    StartedCompletedCounts,
    View,
    ViewName as ViewName,
    ViewShape as ViewShape,
    kind_buffer,
)

__all__ = [
    "View",
    "BufferView",
    "KindBuffer",
    "KindCount",
    "PerKindLatest",
    "StartedCompletedCounts",
    "kind_buffer",
]
```

### Content assertions

- `test ! -e src/substrate/view.py` returns 0.
- `sh -c "! grep -qE '^__all__|^from \.[a-z]' src/substrate/view/_view.py"` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate, substrate.view as v, substrate.view._view as b; assert hasattr(v, '__path__'); assert v.__all__ == ['View', 'BufferView', 'KindBuffer', 'KindCount', 'PerKindLatest', 'StartedCompletedCounts', 'kind_buffer']; assert all(getattr(v, n) is getattr(b, n) for n in v.__all__ + ['ViewName', 'ViewShape']); assert substrate.View is b.View and substrate.ViewName is b.ViewName"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/view/__init__.py src/substrate/view/_view.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/view/__init__.py src/substrate/view/_view.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/view/__init__.py src/substrate/view/_view.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests research/tests --collect-only -q`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel tests/library tests/topology tests/test_public_api.py -q`

## observation contract

- No record changes by design. Conformance and the run records run at the pass close (checklist G).

## done criteria

`substrate.view` is a package stating its names, the code sits in `view/_view.py` with its history, and every command above returns 0.

## notes

- Deck `DECK-layout-parts.md`, part View; Settled 2. Importers of the two names outside `__all__` (`git grep` at `61e620a5`): `ViewName` in `substrate/__init__.py:71` and 15 test and example files; `ViewShape` in `conformance/performance.py:23`, `record/projections/provenance.py:16`, `runtime/run_start.py:28`, `topology/registration.py:24`.
- Cards 712 and 713 copy `ViewShape` and the standard Views to their own private modules; card 714 removes the copies.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
