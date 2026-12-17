# Sprint 053 — `Trigger`, the firing policies and the cooldowns move into `trigger/__init__.py`

```yaml
---
id: 053
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: fold. Written against substrate `93d58d4c` as sprints 020, 043 and 052 leave it.

## scope

Move the code of `src/substrate/trigger/definition.py` (`Logical`, `WallClock`, `Cooldown`, `Once`, `PerEvent`, `PerKey`, `WhileTrue`, `FiringPolicy`, `Trigger`) into `src/substrate/trigger/__init__.py`, and leave `trigger/definition.py` as a module that re-exports the nine names. `Predicate` alone keeps resolving on first use. The property to check: each of the nine names is one object whether read from `substrate.trigger.definition` or from `substrate.trigger`, `trigger/definition.py` defines nothing, and importing `substrate.trigger` does not import `substrate.predicate`.

## prerequisites

- 020, 043 (`trigger/definition.py` is the 130-line file those cards leave)
- 052 (`trigger/__init__.py` holds `Ctx`, `TriggerContext` and the import block quoted in step 1)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/trigger/__init__.py`
- `src/substrate/trigger/definition.py` (130 lines)
- `tests/kernel/test_typed_topology.py`, lines 49–114 (the test this card must keep passing)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the three files above

### Invariants

- `process/signals/current.json` is not modified.
- `substrate.trigger.__all__` stays the eleven names, in the same order.
- `trigger/__init__.py` does not import `substrate.predicate` at module level; `Predicate` is imported for the type checker and served by the module `__getattr__` (deck, Settled 11). `predicate/__init__.py` imports `Ctx` from the trigger package at module level, so the reverse import at module level would be a cycle.
- No class body changes. One decorator is respelled: `@_dataclass(frozen=True)` above `class Trigger` becomes `@dataclass(frozen=True)`, the same function under the name the file already imports.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/trigger/__init__.py`
- `src/substrate/trigger/definition.py`

### Steps

1. In `src/substrate/trigger/__init__.py`, replace the import block, from `from collections.abc import Mapping` through the `)` that closes `from .definition import (`.

   Old:

```python
from collections.abc import Mapping
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any, overload

import msgspec

from ..event import Event, ProducerRef

if TYPE_CHECKING:
    from ..predicate.definition import Predicate as Predicate
    from ..route import Slot
    from ..view.definition import View, ViewShape
    from .definition import (
        Cooldown as Cooldown,
        FiringPolicy as FiringPolicy,
        Logical as Logical,
        Once as Once,
        PerEvent as PerEvent,
        PerKey as PerKey,
        Trigger as Trigger,
        WallClock as WallClock,
        WhileTrue as WhileTrue,
    )
```

   New:

```python
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from enum import StrEnum
from typing import TYPE_CHECKING, Any, overload

import msgspec
from msgspec import Struct

from ..encoding import canonical_bytes
from ..names import TriggerId, always, kebab
from ..event import Event, ProducerRef
from ..producer.definition import Producer

if TYPE_CHECKING:
    from ..predicate.definition import Predicate as Predicate
    from ..route import Slot
    from ..view.definition import View, ViewShape
```

2. In the same file, between the last line of `TriggerContext` (`    staged: Mapping[str, Any]`) and `def __getattr__(name: str) -> Any:`, put two pieces of `src/substrate/trigger/definition.py`, each unchanged but for one line:
   - lines 19–95, from `class Logical(Struct, frozen=True):` to `FiringPolicy = Once | PerEvent | PerKey | WhileTrue`;
   - then two blank lines, then lines 106–130, from the decorator above `class Trigger[E, In]:` to the last line of the file, `        return TriggerId(base if self.namespace is None else f"{self.namespace}-{base}")`. Write line 106 as `@dataclass(frozen=True)`, not `@_dataclass(frozen=True)`.

   Do not copy lines 1–18 (the licence, the docstring, the imports) or lines 96–105 (the three imports marked `# noqa: E402` and the blank lines around them). Keep two blank lines above `class Logical` and two above `def __getattr__`.
3. In the same file, replace the whole of `__getattr__`.

   Old:

```python
def __getattr__(name: str) -> Any:
    if name not in __all__:
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
    if name == "Predicate":
        from ..predicate.definition import Predicate

        value: Any = Predicate
    else:
        from . import definition

        value = getattr(definition, name)
    globals()[name] = value
    return value
```

   New:

```python
def __getattr__(name: str) -> Any:
    if name != "Predicate":
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
    from ..predicate.definition import Predicate

    value: Any = Predicate
    globals()[name] = value
    return value
```

4. Replace the whole of `src/substrate/trigger/definition.py` with:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Re-exports Trigger, the firing policies and the cooldowns at their old path until the last
importer has moved."""

from . import (
    Cooldown,
    FiringPolicy,
    Logical,
    Once,
    PerEvent,
    PerKey,
    Trigger,
    WallClock,
    WhileTrue,
)

__all__ = [
    "Cooldown",
    "FiringPolicy",
    "Logical",
    "Once",
    "PerEvent",
    "PerKey",
    "Trigger",
    "WallClock",
    "WhileTrue",
]
```

5. `uv run --locked --extra dev --python 3.12 ruff format src/substrate/trigger/__init__.py src/substrate/trigger/definition.py`.

### Content assertions

- `grep -c '^class Trigger\[E, In\]:$' src/substrate/trigger/__init__.py` prints `1`.
- `grep -c '^FiringPolicy = Once | PerEvent | PerKey | WhileTrue$' src/substrate/trigger/__init__.py` prints `1`.
- `grep -c '^Cooldown = Logical | WallClock$' src/substrate/trigger/__init__.py` prints `1`.
- `sh -c "! grep -qE 'noqa: E402|_dataclass|from \.definition|from \. import|from \.context' src/substrate/trigger/__init__.py"` returns 0.
- `sh -c "! grep -qE '^(class|def) |^[A-Za-z]+ = ' src/substrate/trigger/definition.py"` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate, substrate.trigger as t, substrate.trigger.definition as d, substrate.predicate.definition as p; assert len(d.__all__) == 9 and all(getattr(d, n) is getattr(t, n) for n in d.__all__); assert t.__all__ == ['Trigger', 'Ctx', 'Predicate', 'Once', 'PerEvent', 'PerKey', 'WhileTrue', 'Logical', 'WallClock', 'Cooldown', 'FiringPolicy']; assert t.Predicate is p.Predicate and t.__dict__['Predicate'] is p.Predicate; assert t.Trigger is substrate.Trigger and t.Once is substrate.Once"` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import sys, types, pathlib; p = types.ModuleType('substrate'); p.__path__ = [str(pathlib.Path('src/substrate').resolve())]; sys.modules['substrate'] = p; import substrate.trigger as t; assert 'substrate.predicate' not in sys.modules and 'substrate.trigger.definition' not in sys.modules; assert t.Trigger.__module__ == 'substrate.trigger'
try:
    t.missing_export
except AttributeError:
    pass
else:
    raise SystemExit(1)"` returns 0.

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

- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_typed_topology.py -q -k test_trigger_import_orders_and_exports` reports `8 passed`.
- `uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py` returns 0 and its last line reads `12 of 12 records match their committed form`. No record changes by design; `PerKey` dedups on the same canonical bytes and a Trigger's derived id comes from the same `kebab`.

## done criteria

`trigger/__init__.py` defines the Trigger, its policies and cooldowns with every import at the top, serves `Predicate` on first use, `trigger/definition.py` re-exports nine names, the import-order test passes eight times, and every command above returns 0.

## notes

- Inventory instance P3; deck, Settled 11.
- Line numbers of `trigger/definition.py`: the file was 136 lines at `2f3fb7fc`; sprint 043 replaced its seven-line docstring with one line, so every line from the old line 10 on sits six lines higher. Sprint 020 changed two import lines and no count.
- The three imports the old file made mid-module with `# noqa: E402` (`StrEnum`, `Producer`, `dataclass as _dataclass`) are made at the top of the package file; `dataclass` is already imported there for `TriggerContext`, which is why the decorator is respelled.
- `Trigger.when` is annotated `Predicate[E]`. The file has `from __future__ import annotations` (sprint 052), so the annotation is never evaluated and the type-checker import is enough; `get_type_hints` is called on no Trigger (card 009, notes).
- The test's checks, against this card: `substrate.trigger.definition.__file__` is still `trigger/definition.py`; each of the nine names read from that module is the object the package defines; `facade.__dict__[name]` holds each because the class statements and the two assignments bind them; `facade.Predicate` comes from `__getattr__`, which stores it in the module's globals; `facade.missing_export` raises `AttributeError`.
- At run time `trigger/__init__.py` now imports `substrate.encoding`, `substrate.names`, `substrate.event` and `substrate.producer.definition`. None imports `substrate.trigger` or `substrate.predicate` at module level, so each of the test's four first imports still works. All are members of the bottom layer of the import contract.
- No file outside `trigger/` imports `substrate.trigger.definition` (`git grep -nE 'trigger\.definition|trigger import definition' -- src tests scripts research` prints only lines 54 and 80 of `tests/kernel/test_typed_topology.py`); the re-export stays until sprint 123, after sprint 121 has changed the test.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
