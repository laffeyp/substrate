# Sprint 022 — `route.py` becomes the package `route/`

---
id: 022
status: pending
phase: 1
pass_kind: architecture
---

## scope

Move `src/substrate/route.py` to `src/substrate/route/route.py` and create `src/substrate/route/__init__.py`, which exports `Route` and `Slot`. The checkable property: `substrate.route` is a package that states its names, and every importer of `substrate.route` keeps working.

## prerequisites

- 001

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "The target tree" and "Package faces"
- `src/substrate/route.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- `Slot.wire_name` and `Route.id` derive the same names
- `route/route.py` imports `_support.names`, which at this commit imports only `utils`; no cycle

## artifact contract

### Files created

- `src/substrate/route/__init__.py`
- `src/substrate/route/route.py`, moved from `src/substrate/route.py`

### Files modified

- none

### Edits

Run `mkdir -p src/substrate/route` and `git mv src/substrate/route.py src/substrate/route/route.py`.

`src/substrate/route/route.py`, lines 3–4, old:

```python
"""Slot and Route — Route targets and the Route declaration (r4:911). Split out of
declaration.py."""
```

New:

```python
"""Slot and Route: where a Route stages a value, and the rule that stages it."""
```

`src/substrate/route/route.py`, line 14 of the file before this card, old:

```python
from ._support.names import RouteId, kebab
```

New:

```python
from .._support.names import RouteId, kebab
```

Create `src/substrate/route/__init__.py`:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The Route part: the Route declaration and the Slot it stages a value into."""

from .route import Route, Slot

__all__ = ["Route", "Slot"]
```

### Content assertions

- `test ! -e src/substrate/route.py` returns 0
- `grep -q "^class Route" src/substrate/route/route.py` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/route/route.py src/substrate/route/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/route/route.py src/substrate/route/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/route/route.py src/substrate/route/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/route/route.py src/substrate/route/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "route/route.py or route/__init__.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/kernel/test_routes.py tests/kernel/test_typed_topology.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

`route/` replaces `route.py`, `substrate.route` gives `Route` and `Slot`, and the checks return 0.

## notes

Card 023 gives `route/route.py` its `RouteId` and ends its import of `_support`; card 045 adds `RouteId` to the face. `pyproject.toml` needs no change: its contracts name `substrate.route`, which is now the package.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
