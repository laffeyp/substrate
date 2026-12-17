# Sprint 052 — `Ctx` and `TriggerContext` move into `trigger/__init__.py`

```yaml
---
id: 052
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: fold. Written against substrate `93d58d4c` as sprint 009 leaves it.

## scope

Move the two classes of `src/substrate/trigger/context.py`, `Ctx` and `TriggerContext`, into `src/substrate/trigger/__init__.py`, and leave `trigger/context.py` as a module that re-exports them. The other ten names of the package keep resolving on first use, as today. The property to check: `substrate.trigger.context.Ctx is substrate.trigger.Ctx`, the same for `TriggerContext`, and `trigger/context.py` defines no class.

## prerequisites

- 009 (`trigger/context.py` is the 57-line file that card leaves, holding `Ctx` at lines 20–50 and `TriggerContext` at lines 53–57)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/trigger/__init__.py` (53 lines)
- `src/substrate/trigger/context.py` (57 lines)
- `tests/kernel/test_typed_topology.py`, lines 49–114 (the test this card must keep passing)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the three files above

### Invariants

- `process/signals/current.json` is not modified.
- `substrate.trigger.__all__` stays the eleven names it lists today, in the same order; `TriggerContext` is not added.
- `trigger/__init__.py` imports at module level only the standard library, `msgspec` and `..event`. `tests/kernel/test_typed_topology.py` imports `substrate.trigger`, `substrate.trigger.context`, `substrate.trigger.definition` and `substrate.predicate.definition` each first, under a `substrate` package whose `__init__.py` has not run.
- `Predicate` and the nine names of `trigger/definition.py` still resolve through the module `__getattr__`, and an unknown attribute still raises `AttributeError`.
- No class body changes.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/trigger/__init__.py`
- `src/substrate/trigger/context.py`

### Steps

1. In `src/substrate/trigger/__init__.py`, replace lines 5–9, from `from typing import TYPE_CHECKING, Any` through `    from .context import Ctx`. Line 10, `    from .definition import (`, and the ten lines after it stay.

   Old:

```python
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from ..predicate.definition import Predicate as Predicate
    from .context import Ctx
```

   New:

```python
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any, overload

import msgspec

from ..event import Event, ProducerRef

if TYPE_CHECKING:
    from ..predicate.definition import Predicate as Predicate
    from ..route import Slot
    from ..view.definition import View, ViewShape
```

2. In the same file, between the `]` that closes `__all__` and `def __getattr__(name: str) -> Any:`, put lines 20–57 of `src/substrate/trigger/context.py`, unchanged: from `class Ctx[E]:` to `    staged: Mapping[str, Any]`. That is the whole of `Ctx`, two blank lines, `@dataclass(frozen=True)` and the whole of `TriggerContext`. Keep two blank lines above `class Ctx[E]:` and two above `def __getattr__`.
3. In `__getattr__` of the same file, take out the branch for `Ctx`.

   Old:

```python
        value: Any = Predicate
    elif name == "Ctx":
        from .context import Ctx

        value = Ctx
    else:
```

   New:

```python
        value: Any = Predicate
    else:
```

4. Replace the whole of `src/substrate/trigger/context.py` with:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Re-exports Ctx and TriggerContext at their old path until the last importer has moved."""

from . import Ctx, TriggerContext

__all__ = ["Ctx", "TriggerContext"]
```

5. `uv run --locked --extra dev --python 3.12 ruff format src/substrate/trigger/__init__.py src/substrate/trigger/context.py`.

### Content assertions

- `grep -c '^class Ctx\[E\]:$' src/substrate/trigger/__init__.py` prints `1`.
- `grep -c '^class TriggerContext:$' src/substrate/trigger/__init__.py` prints `1`.
- `sh -c "! grep -q 'from \.context' src/substrate/trigger/__init__.py"` returns 0.
- `sh -c "! grep -qE '^(class|def) ' src/substrate/trigger/context.py"` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import dataclasses, substrate, substrate.trigger as t, substrate.trigger.context as c; assert c.Ctx is t.Ctx is substrate.Ctx and c.TriggerContext is t.TriggerContext; assert [f.name for f in dataclasses.fields(t.TriggerContext)] == ['event', 'views', 'staged']; assert t.__all__ == ['Trigger', 'Ctx', 'Predicate', 'Once', 'PerEvent', 'PerKey', 'WhileTrue', 'Logical', 'WallClock', 'Cooldown', 'FiringPolicy']; assert t.Trigger is substrate.Trigger"` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import sys, types, pathlib; p = types.ModuleType('substrate'); p.__path__ = [str(pathlib.Path('src/substrate').resolve())]; sys.modules['substrate'] = p; import substrate.trigger; assert sorted(m for m in sys.modules if m.startswith('substrate.')) == ['substrate.event', 'substrate.trigger']"` returns 0. (Under a bare `substrate` package, importing the trigger package loads `substrate.event` and nothing else of the library.)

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

- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_typed_topology.py -q -k test_trigger_import_orders_and_exports` reports `8 passed`: four modules imported first, each under the installed package and under a bare one.
- `uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py` returns 0 and its last line reads `12 of 12 records match their committed form`. No record changes by design.

## done criteria

`trigger/__init__.py` defines `Ctx` and `TriggerContext`, `trigger/context.py` re-exports them, the import-order test passes eight times, and every command above returns 0.

## notes

- Inventory instance P3. The description of `trigger/__init__.py`, "Trigger declarations, firing policies, and typed evaluation context.", already opens with one plain sentence (inventory, concern 5) and stays.
- `from __future__ import annotations` is added because `TriggerContext` annotates `views` with `ViewShape`, which is imported for the type checker only; the same line stood at the top of `trigger/context.py`.
- `Ctx.__getitem__` keeps its own `from ..route import Slot`, inside the method; from `trigger/__init__.py` the two dots still name `substrate.route`.
- The test's checks, against this card: `substrate.trigger.context.__file__` is still `trigger/context.py`; `getattr(context, 'Ctx')` is the class the package defines; `facade.__dict__['Ctx']` holds it because the class statement binds it; `get_origin` of the argument of `Predicate.__value__` is that same class, since `predicate/__init__.py` (sprint 048) imports `Ctx` from `..trigger.context`.
- Four files outside the chunk import `substrate.trigger.context`; they move in sprints 054–108. The chunk's own importers move in sprints 109–114.
- `substrate.trigger.context` stays a member of the bottom layer of the import contract; it now imports `substrate.trigger`, which imports `substrate.event` at run time and bottom-layer modules for the type checker.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
