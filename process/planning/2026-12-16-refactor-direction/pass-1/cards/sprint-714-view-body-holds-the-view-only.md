# Sprint 714 — `view/_view.py` holds the View declaration only

```yaml
---
id: 714
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: remove (second half of the moves in cards 712 and 713). Written against substrate `61e620a5` as cards 711–713 leave it.

## scope

Remove from `src/substrate/view/_view.py` the copies of `ViewShape` and of the standard Views that cards 712 and 713 moved, drop the imports only they used, and replace the module docstring with one sentence that says what the file now holds. The property to check: `_view.py` defines `ViewName` and `View` and nothing else public, and `substrate.view` serves the same nine names.

## prerequisites

- 711 (`view/_view.py` reads as that card leaves it: `view.py` of `61e620a5` with two import lines changed and its last ten lines, the `__all__` block, removed)
- 712, 713 (`view/__init__.py` imports nothing from `._view` but `View` and `ViewName`)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/view/_view.py`

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- `src/substrate/view/_view.py`

### Invariants

- `process/signals/current.json` is not modified.
- `ViewName` and `View`, with the NOTE comment above `View`, are not changed.
- Only `_view.py` changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/view/_view.py`

### Steps

1. Delete lines 41–145, the end of the file: from the first of the two blank lines after `        return ViewName(self.name if self.namespace is None else f"{self.namespace}-{self.name}")` (line 40) to the last line, `    )`, which closes `kind_buffer`. These lines are `ViewShape` (quoted in card 712), and the five standard View classes and `kind_buffer` (quoted in card 713). The file then ends with line 40 and a newline.
2. Replace the docstring and the imports.

   Old:

```python
"""View: a projection over the Bus, the shape of the object it makes, and the standard Views."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from enum import StrEnum
from types import MappingProxyType
from typing import Any, NewType, Protocol, runtime_checkable

import msgspec

from ..names import kebab
from ..event import (
    PRODUCER_CANCELLED,
    PRODUCER_COMPLETED,
    PRODUCER_FAILED,
    PRODUCER_STARTED,
    Event,
    Subscription,
)


ViewName = NewType("ViewName", str)
```

   New:

```python
"""View: a projection over the Bus, declared by its name, its factory and its decoder."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Any, NewType


ViewName = NewType("ViewName", str)
```

### Content assertions

- `sh -c "! grep -qE 'ViewShape|BufferView|KindBuffer|KindCount|PerKindLatest|StartedCompletedCounts|kind_buffer|msgspec|kebab|Subscription' src/substrate/view/_view.py"` returns 0.
- `tail -n 1 src/substrate/view/_view.py` prints `        return ViewName(self.name if self.namespace is None else f"{self.namespace}-{self.name}")`.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.view as v, substrate.view._view as b; assert {n for n in vars(b) if not n.startswith('_') and n not in ('annotations', 'Callable', 'dataclass', 'Any', 'NewType')} == {'ViewName', 'View'}; assert all(hasattr(v, n) for n in v.__all__ + ['ViewName', 'ViewShape'])"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/view/_view.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/view/_view.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/view/_view.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests research/tests --collect-only -q`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel tests/library tests/topology tests/test_public_api.py -q`

## observation contract

- No record changes by design. Conformance and the run records run at the pass close (checklist G).

## done criteria

The View part is `__init__.py`, `_view.py`, `_view_shape.py` and `_standard_views.py`, one concern each, and every command above returns 0.

## notes

- Deck `DECK-layout-parts.md`, part View. Step 1 runs before step 2 so that the line numbers are those of the file as card 711 leaves it.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 1 file, one concept.
