# Sprint 706 — `route/_route.py` holds the Route only

```yaml
---
id: 706
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: remove (second half of the move in card 705). Written against substrate `61e620a5` as cards 704 and 705 leave it.

## scope

Remove from `src/substrate/route/_route.py` the copy of `Slot` that card 705 moved, import `Slot` from `._slot` for the `Route.into` annotation, drop `msgspec`, which only `Slot` used, and replace the module docstring with one sentence that says what the file now holds. The property to check: `_route.py` defines `RouteId` and `Route` and nothing else public, and `substrate.route` serves the same three names.

## prerequisites

- 704 (`route/_route.py` reads as that card leaves it)
- 705 (`route/_slot.py` exists; `route/__init__.py` imports `Slot` from it)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/route/_route.py`

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- `src/substrate/route/_route.py`

### Invariants

- `process/signals/current.json` is not modified.
- `RouteId` and `Route` are not changed.
- Only `_route.py` changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/route/_route.py`

### Steps

1. Replace the head of the file, from the docstring to the end of `Slot`.

   Old:

```python
"""Slot and Route: where a Route stages a value, and the rule that stages it."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any, NewType

import msgspec

from ..names import kebab


RouteId = NewType("RouteId", str)


@dataclass(frozen=True)
class Slot[S]:
    of: type[S]
    name: str = ""
    namespace: str | None = None

    @property
    def wire_name(self) -> str:
        base = self.name or kebab(getattr(self.of, "__name__", str(self.of)))
        return base if self.namespace is None else f"{self.namespace}-{base}"

    def decode(self, raw: Any) -> S:
        return msgspec.convert(raw, self.of)


@dataclass(frozen=True)
class Route[E, S]:
```

   New:

```python
"""Route: the rule that turns an event into a value staged in a Slot."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any, NewType

from ..names import kebab
from ._slot import Slot


RouteId = NewType("RouteId", str)


@dataclass(frozen=True)
class Route[E, S]:
```

### Content assertions

- `sh -c "! grep -qE 'class Slot|msgspec' src/substrate/route/_route.py"` returns 0.
- `grep -c '^from \._slot import Slot$' src/substrate/route/_route.py` prints `1`.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.route as r, substrate.route._route as b, substrate.route._slot as s; assert {n for n in vars(b) if not n.startswith('_') and n not in ('annotations', 'Callable', 'dataclass', 'Any', 'NewType', 'kebab', 'Slot')} == {'RouteId', 'Route'}; assert b.Slot is s.Slot is r.Slot; assert r.__all__ == ['RouteId', 'Slot', 'Route']"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/route/_route.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/route/_route.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/route/_route.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests research/tests --collect-only -q`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel tests/library tests/topology tests/test_public_api.py -q`

## observation contract

- No record changes by design. Conformance and the run records run at the pass close (checklist G).

## done criteria

The Route part is `__init__.py`, `_route.py` and `_slot.py`, one concern each, and every command above returns 0.

## notes

- Deck `DECK-layout-parts.md`, part Route.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 1 file, one concept.
