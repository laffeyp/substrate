# Sprint 707 — `producer.py` becomes the package `producer/`

```yaml
---
id: 707
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: move. Written against substrate `61e620a5`.

## scope

Move `src/substrate/producer.py` with `git mv` to `src/substrate/producer/_producer.py`, its three relative imports gaining a dot and its `__all__` moving out, and add `src/substrate/producer/__init__.py`, which imports the module's public names from `._producer`: the four of today's `__all__` (`Producer`, `Body`, `ContextBody`, `on_failure`), listed in `__all__` unchanged, and the four other public names (`ProducerKind`, `ProducerShape`, `ProducerFactory`, `EmbeddedShape`), re-exported by the redundant-alias form. The property to check: `substrate.producer` is a package, its `__all__` is today's four names in today's order, and all eight names are the objects `substrate.producer._producer` defines.

## prerequisites

- none (substrate `61e620a5`)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/producer.py`

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- `src/substrate/producer.py`

### Invariants

- `process/signals/current.json` is not modified.
- Only the three import lines and the `__all__` line below change in the moved file.
- `pyproject.toml` is not changed: its contracts name `substrate.producer`, which import-linter reads as the package and every module under it.

## artifact contract

### Files created

- `src/substrate/producer/__init__.py`

### Files modified

- `src/substrate/producer.py` (moved to `src/substrate/producer/_producer.py`)

### Steps

1. `mkdir src/substrate/producer`
2. `git mv src/substrate/producer.py src/substrate/producer/_producer.py`
3. In `src/substrate/producer/_producer.py`, lines 13–17:

   Old:

```python
from .names import kebab
from .event import Event

if TYPE_CHECKING:
    from .topology.registration import Budget
```

   New:

```python
from ..names import kebab
from ..event import Event

if TYPE_CHECKING:
    from ..topology.registration import Budget
```

4. In the same file, the end of the file:

   Old:

```python
    return wrapped


__all__ = ["Producer", "Body", "ContextBody", "on_failure"]
```

   New:

```python
    return wrapped
```

5. Create `src/substrate/producer/__init__.py` with exactly this text:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The Producer part: its public names, from the private modules beside this file."""

from ._producer import (
    Body,
    ContextBody,
    EmbeddedShape as EmbeddedShape,
    Producer,
    ProducerFactory as ProducerFactory,
    ProducerKind as ProducerKind,
    ProducerShape as ProducerShape,
    on_failure,
)

__all__ = ["Producer", "Body", "ContextBody", "on_failure"]
```

### Content assertions

- `test ! -e src/substrate/producer.py` returns 0.
- `sh -c "! grep -qE '^__all__|^from \.[a-z]|^    from \.[a-z]' src/substrate/producer/_producer.py"` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate, substrate.producer as p, substrate.producer._producer as b; assert hasattr(p, '__path__'); assert p.__all__ == ['Producer', 'Body', 'ContextBody', 'on_failure']; names = p.__all__ + ['ProducerKind', 'ProducerShape', 'ProducerFactory', 'EmbeddedShape']; assert all(getattr(p, n) is getattr(b, n) for n in names); assert substrate.Producer is b.Producer and substrate.on_failure is b.on_failure"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/producer/__init__.py src/substrate/producer/_producer.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/producer/__init__.py src/substrate/producer/_producer.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/producer/__init__.py src/substrate/producer/_producer.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests research/tests --collect-only -q`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel tests/library tests/topology tests/test_public_api.py -q`

## observation contract

- No record changes by design. Conformance and the run records run at the pass close (checklist G).

## done criteria

`substrate.producer` is a package stating its names, the code sits in `producer/_producer.py` with its history, and every command above returns 0.

## notes

- Deck `DECK-layout-parts.md`, part Producer; Settled 2 (the four names outside `__all__` stay importable; under `mypy --strict`, `no_implicit_reexport` needs the `X as X` form, and ruff reads it as an explicit re-export).
- Importers of the names outside `__all__` (`git grep` at `61e620a5`): `ProducerShape` in `topology/registration.py:22`, `EmbeddedShape` in `topology/definition.py:9`, `ProducerFactory` in `tests/kernel/test_producer_runs_from_declaration.py:16`; `ProducerKind` has none outside the module and is re-exported all the same, since the package states every public name the module defined.
- Cards 708 and 709 copy the runtime shapes and `on_failure` to their own private modules; card 710 removes the copies.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
