# Sprint 009 — `TriggerContext` moves beside the Trigger's context

```yaml
---
id: 009
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: fold. Written against substrate `2f3fb7fc` as sprints 007 and 008 leave it.

## scope

Move the dataclass `TriggerContext` from `src/substrate/_support/contracts.py` into `src/substrate/trigger/context.py`, which leaves `contracts.py` holding nothing of its own: it becomes a module that re-exports the five shapes from the parts they now sit beside. The property to check: `substrate._support.contracts.TriggerContext is substrate.trigger.context.TriggerContext`, and `contracts.py` defines no class.

## prerequisites

- 007
- 008

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/_support/contracts.py`
- `src/substrate/trigger/context.py` (48 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- `TriggerContext` stays a frozen dataclass with the fields `event`, `views`, `staged`, in that order.
- `src/substrate/trigger/context.py` imports at module level only `msgspec`, the standard library and `..event`; `ViewShape` is imported under `TYPE_CHECKING`, beside `View`. `tests/kernel/test_typed_topology.py` imports this module first and alone, under a `substrate` package whose `__init__.py` has not run.
- `src/substrate/trigger/__init__.py` is not changed; its `__all__` stays the eleven names that test asserts.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/trigger/context.py`
- `src/substrate/_support/contracts.py`

### Steps

1. In `src/substrate/trigger/context.py`, replace the import block.

   Old (lines 7–15):

```python
from typing import TYPE_CHECKING, Any, overload

import msgspec

from ..event import ProducerRef

if TYPE_CHECKING:
    from ..route import Slot
    from ..view.definition import View
```

   New:

```python
from collections.abc import Mapping
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any, overload

import msgspec

from ..event import Event, ProducerRef

if TYPE_CHECKING:
    from ..route import Slot
    from ..view.definition import View, ViewShape
```

2. At the end of `src/substrate/trigger/context.py`, after the last line of `Ctx.__getitem__`, add two blank lines and:

```python
@dataclass(frozen=True)
class TriggerContext:
    event: Event
    views: Mapping[str, ViewShape]
    staged: Mapping[str, Any]
```

3. Replace the whole of `src/substrate/_support/contracts.py` with:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Re-exports the Producer, View and Trigger shapes at their old path until the last importer has
moved."""

from ..producer.definition import EmbeddedShape, ProducerFactory, ProducerShape
from ..trigger.context import TriggerContext
from ..view.definition import ViewShape

__all__ = ["EmbeddedShape", "ProducerFactory", "ProducerShape", "TriggerContext", "ViewShape"]
```

4. `uv run --locked --extra dev --python 3.12 ruff format src/substrate/trigger/context.py src/substrate/_support/contracts.py`.

### Content assertions

- `grep -c '^class TriggerContext:$' src/substrate/trigger/context.py` prints `1`.
- `sh -c "! grep -qE '^(class|def) |§' src/substrate/_support/contracts.py"` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import dataclasses, substrate._support.contracts as o, substrate.trigger.context as n; assert o.TriggerContext is n.TriggerContext; assert [f.name for f in dataclasses.fields(n.TriggerContext)] == ['event', 'views', 'staged']"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/trigger/context.py src/substrate/_support/contracts.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/trigger/context.py src/substrate/_support/contracts.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/trigger/context.py src/substrate/_support/contracts.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_typed_topology.py tests/library/test_joins.py tests/kernel/test_routes.py tests/kernel/test_runtime.py -q`

## observation contract

- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

`TriggerContext` is defined in `trigger/context.py`, `contracts.py` is a re-export of five names and defines nothing, and every command above returns 0.

## notes

- Inventory instances N7 (third of three) and D3.
- The file has `from __future__ import annotations`, so the dataclass never evaluates the annotation `Mapping[str, ViewShape]`; the same was true in `contracts.py`. `git grep -n get_type_hints -- src tests research scripts` finds one use, on `CommandMetadata` in `tests/agents/models/test_capability_protocols.py`; nothing resolves the annotations of `TriggerContext`.
- `substrate._support`, `substrate.trigger.context`, `substrate.view.definition` and `substrate.producer.definition` share the bottom layer of the import contract.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
