# Sprint 047 — the standard Views move into `view/__init__.py`

```yaml
---
id: 047
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: fold. Written against substrate `93d58d4c` as sprints 019, 044 and 046 leave it.

## scope

Move the code of `src/substrate/view/standard.py` (five View classes and `kind_buffer`) into `src/substrate/view/__init__.py`, in place of the import that 046 left at the bottom of that file, and leave `view/standard.py` as a module that re-exports the six names. The property to check: each of the six names is one object whether read from `substrate.view.standard` or from `substrate.view`, and `view/standard.py` defines no class and no function.

## prerequisites

- 019, 044 (`view/standard.py` is the 116-line file those cards leave)
- 046 (`view/__init__.py` holds `View`, `ViewShape`, the late import and `__all__`)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/view/standard.py` (116 lines)
- `src/substrate/view/__init__.py`

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- No class body and no line of `kind_buffer` changes; the `# type: ignore[valid-type]` on its last lambda stays on its line.
- NOTE 9 (two comment lines above `class View`) stays word for word where it is.
- `substrate.view.__all__` stays the same seven names in the same order.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/view/__init__.py`
- `src/substrate/view/standard.py`

### Steps

1. In `src/substrate/view/__init__.py`, replace the import block under `from __future__ import annotations`.

   Old:

```python
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any, Protocol, runtime_checkable

from ..names import ViewName
from ..event import Event, Subscription
```

   New:

```python
from collections.abc import Callable
from dataclasses import dataclass
from enum import StrEnum
from types import MappingProxyType
from typing import Any, Protocol, runtime_checkable

import msgspec

from ..names import ViewName, kebab
from ..event import (
    PRODUCER_CANCELLED,
    PRODUCER_COMPLETED,
    PRODUCER_FAILED,
    PRODUCER_STARTED,
    Event,
    Subscription,
)
```

2. In the same file, delete the eight lines of the late import, from `from .standard import (  # noqa: E402` through its closing `)`. In their place put lines 24–116 of `src/substrate/view/standard.py`, unchanged: from `class BufferView:` to the `    )` that closes the `return View(` of `kind_buffer`. Do not copy lines 1–23 (the licence, the docstring and the imports). `__all__ = [` then follows `kind_buffer` after two blank lines.
3. Replace the whole of `src/substrate/view/standard.py` with:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Re-exports the standard Views at their old path until the last importer has moved."""

from . import (
    BufferView,
    KindBuffer,
    KindCount,
    PerKindLatest,
    StartedCompletedCounts,
    kind_buffer,
)

__all__ = [
    "BufferView",
    "KindBuffer",
    "KindCount",
    "PerKindLatest",
    "StartedCompletedCounts",
    "kind_buffer",
]
```

4. `uv run --locked --extra dev --python 3.12 ruff format src/substrate/view/__init__.py src/substrate/view/standard.py`.

### Content assertions

- `grep -c '^class ' src/substrate/view/__init__.py` prints `7`.
- `grep -c '^def kind_buffer\[E: msgspec.Struct\]' src/substrate/view/__init__.py` prints `1`.
- `sh -c "! grep -qE 'noqa: E402|from \.standard|from \.definition' src/substrate/view/__init__.py"` returns 0.
- `grep -c '^# NOTE: To me, the view is connected to a bus always' src/substrate/view/__init__.py` prints `1`.
- `sh -c "! grep -qE '^(class|def) ' src/substrate/view/standard.py"` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate, substrate.view as v, substrate.view.standard as s, substrate.view.definition as d; assert len(s.__all__) == 6 and all(getattr(s, n) is getattr(v, n) is getattr(substrate, n) for n in s.__all__); assert v.__all__ == ['View', 'BufferView', 'KindBuffer', 'KindCount', 'PerKindLatest', 'StartedCompletedCounts', 'kind_buffer']; assert d.View is v.View; assert v.KindCount.__module__ == 'substrate.view'"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check .`
- `uv run --locked --extra dev --python 3.12 ruff format --check .`
- `uv run --locked --extra dev --python 3.12 mypy`
- `uv run --locked --extra dev --python 3.12 lint-imports`
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel tests/library tests/topology tests/record tests/test_public_api.py -q`
- `uv run --locked --extra dev --python 3.12 substrate conformance --no-perf`

## observation contract

- `uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py` returns 0 and its last line reads `12 of 12 records match their committed form`. No record changes by design; `kind_buffer` derives its view name from the same `kebab`.

## done criteria

`view/__init__.py` holds `View`, `ViewShape`, the five standard View classes and `kind_buffer` with every import at the top, `view/standard.py` re-exports six names, and every command above returns 0.

## notes

- Inventory instance P2. The description of `view/__init__.py` was set by sprint 046 and already names the standard Views.
- Line numbers of `view/standard.py`: the file was 121 lines at `2f3fb7fc`; sprint 044 replaced its six-line docstring with one line, so `class BufferView:` is line 24 and the last line of `kind_buffer` is line 116. Sprint 019 changed two import lines and no count.
- 22 files outside the chunk import `substrate.view.standard`; they keep working through the re-export and move in sprints 054–108.
- `tests/kernel/test_vocabulary_parity.py:44` is the one test that compares a `__module__`, and it reads `substrate.runtime.lifecycle_events` (inventory, search S12); the standard Views' `__module__` changing to `substrate.view` is read by nothing.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
