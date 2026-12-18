# Sprint 708 — the runtime shapes move to `producer/_shapes.py`

```yaml
---
id: 708
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: move (first half: copy and point the package at the copy). Written against substrate `61e620a5` as card 707 leaves it.

## scope

Create `src/substrate/producer/_shapes.py` holding `ProducerShape`, `ProducerFactory` and `EmbeddedShape`, copied from `src/substrate/producer/_producer.py`, and change `src/substrate/producer/__init__.py` to import those three names from `._shapes`. Card 710 removes the copies left in `_producer.py`. The property to check: the three names in `substrate.producer` are the objects `substrate.producer._shapes` defines, and `__all__` is unchanged.

## prerequisites

- 707 (`producer/__init__.py` and `producer/_producer.py` exist)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/producer/__init__.py`
- `src/substrate/producer/_producer.py`

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- `src/substrate/producer/__init__.py`
- `src/substrate/producer/_producer.py`

### Invariants

- `process/signals/current.json` is not modified.
- `src/substrate/producer/_producer.py` is not modified by this card.
- The three definitions are carried character for character.

## artifact contract

### Files created

- `src/substrate/producer/_shapes.py`

### Files modified

- `src/substrate/producer/__init__.py`

### Steps

1. Create `src/substrate/producer/_shapes.py` with exactly this text:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The shapes the runtime drives: a running Producer, its factory, and an embedded run."""

from __future__ import annotations

from collections.abc import AsyncIterable, Callable
from typing import Any, Protocol, runtime_checkable

from ..event import Event


@runtime_checkable
class ProducerShape(Protocol):
    def __call__(self, input: Any) -> AsyncIterable[Event]: ...


ProducerFactory = Callable[[], ProducerShape]


@runtime_checkable
class EmbeddedShape(Protocol):
    @property
    def export_map(self) -> dict[str, str]: ...

    def start(self) -> ProducerShape: ...
```

2. In `src/substrate/producer/__init__.py`:

   Old:

```python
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
```

   New:

```python
from ._producer import (
    Body,
    ContextBody,
    Producer,
    ProducerKind as ProducerKind,
    on_failure,
)
from ._shapes import (
    EmbeddedShape as EmbeddedShape,
    ProducerFactory as ProducerFactory,
    ProducerShape as ProducerShape,
)
```

### Content assertions

- `test -f src/substrate/producer/_shapes.py` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.producer as p, substrate.producer._shapes as s, substrate.topology.registration as r, substrate.topology.definition as d; assert all(getattr(p, n) is getattr(s, n) for n in ('ProducerShape', 'ProducerFactory', 'EmbeddedShape')); assert r.ProducerShape is s.ProducerShape and d.EmbeddedShape is s.EmbeddedShape; assert p.__all__ == ['Producer', 'Body', 'ContextBody', 'on_failure']"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/producer/__init__.py src/substrate/producer/_shapes.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/producer/__init__.py src/substrate/producer/_shapes.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/producer/__init__.py src/substrate/producer/_shapes.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests research/tests --collect-only -q`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel tests/library tests/topology tests/test_public_api.py -q`

## observation contract

- No record changes by design. Conformance and the run records run at the pass close (checklist G).

## done criteria

The runtime shapes live in `producer/_shapes.py`, the package serves them from there, and every command above returns 0.

## notes

- Deck `DECK-layout-parts.md`, part Producer, concern "runtime shapes"; Settled 3. The two Protocols are `runtime_checkable`; every `isinstance` check against them imports them through `substrate.producer`, so all reach the copy in `_shapes.py` after this card.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
