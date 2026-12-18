# Sprint 720 — `completed` moves to `predicate/_completed.py`

```yaml
---
id: 720
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: move (first half: copy and point the package at the copy). Written against substrate `61e620a5` as card 719 leaves it.

## scope

Create `src/substrate/predicate/_completed.py` holding `completed`, copied from `src/substrate/predicate/_predicate.py`, and change `src/substrate/predicate/__init__.py` to import `completed` from `._completed`. Card 721 removes the copy left in `_predicate.py`. The property to check: `substrate.predicate.completed` and `substrate.completed` are the function defined in `substrate.predicate._completed`, and `__all__` is unchanged.

## prerequisites

- 719 (`predicate/__init__.py` and `predicate/_predicate.py` exist)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/predicate/__init__.py`
- `src/substrate/predicate/_predicate.py`

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- `src/substrate/predicate/__init__.py`
- `src/substrate/predicate/_predicate.py`

### Invariants

- `process/signals/current.json` is not modified.
- `src/substrate/predicate/_predicate.py` is not modified by this card.
- The function is carried character for character, with the blank line that opens its body.

## artifact contract

### Files created

- `src/substrate/predicate/_completed.py`

### Files modified

- `src/substrate/predicate/__init__.py`

### Steps

1. Create `src/substrate/predicate/_completed.py` with exactly this text:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""completed: a rule that holds on the ProducerCompleted event of a given Producer."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any, TYPE_CHECKING

from ..event import PRODUCER_COMPLETED

if TYPE_CHECKING:
    from ..producer import Producer


def completed(p: "Producer[Any, Any]") -> Callable[[Any], bool]:

    def when(c: Any) -> bool:
        return (
            c.event is not None
            and getattr(c.event, "kind", "") == PRODUCER_COMPLETED
            and isinstance(getattr(c.event, "payload", None), dict)
            and c.event.payload.get("producer", {}).get("kind") == p.kind
        )

    return when
```

2. In `src/substrate/predicate/__init__.py`:

   Old:

```python
from ._predicate import Predicate, completed
```

   New:

```python
from ._completed import completed
from ._predicate import Predicate
```

### Content assertions

- `test -f src/substrate/predicate/_completed.py` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate, substrate.predicate as p, substrate.predicate._completed as c; assert p.completed is c.completed is substrate.completed; assert p.__all__ == ['Predicate', 'completed']"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/predicate/__init__.py src/substrate/predicate/_completed.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/predicate/__init__.py src/substrate/predicate/_completed.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/predicate/__init__.py src/substrate/predicate/_completed.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests research/tests --collect-only -q`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel tests/library tests/topology tests/test_public_api.py -q`

## observation contract

- `uv run --locked --extra dev --python 3.12 python -m pytest "tests/kernel/test_typed_topology.py::test_trigger_import_orders_and_exports" -q` returns 0 with 4 passed.
- No record changes by design. Conformance and the run records run at the pass close (checklist G).

## done criteria

`completed` lives in `predicate/_completed.py`, the package serves it from there, and every command above returns 0.

## notes

- Deck `DECK-layout-parts.md`, part Predicate, concern "the completed rule"; Settled 3. The NOTE comment of `predicate.py` is about the alias and stays with it in `_predicate.py`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
