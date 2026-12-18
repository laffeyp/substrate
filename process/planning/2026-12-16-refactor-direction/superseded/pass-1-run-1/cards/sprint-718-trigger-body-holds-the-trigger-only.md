# Sprint 718 — `trigger/_trigger.py` holds the Trigger only

```yaml
---
id: 718
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: remove (second half of the moves in cards 716 and 717). Written against substrate `61e620a5` as cards 715–717 leave it.

## scope

Remove from `src/substrate/trigger/_trigger.py` the copies of `Ctx`, `TriggerContext` and the firing policies and cooldowns that cards 716 and 717 moved; import `Ctx`, `Cooldown` and `FiringPolicy` from `._context` and `._firing_policy` for the annotations of `Trigger`; drop the imports only the moved code used; and replace the module docstring with one sentence that says what the file now holds. The property to check: `_trigger.py` defines `TriggerId`, `always` and `Trigger` and nothing else public, and `substrate.trigger` serves the same names.

## prerequisites

- 715 (`trigger/_trigger.py` reads as that card leaves it)
- 716, 717 (`trigger/_context.py` and `trigger/_firing_policy.py` exist; `trigger/__init__.py` imports nothing from `._trigger` but `Trigger`, `TriggerId`, `always`)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/trigger/_trigger.py`

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- `src/substrate/trigger/_trigger.py`

### Invariants

- `process/signals/current.json` is not modified.
- `TriggerId`, `always` and `Trigger` are not changed.
- `_trigger.py` does not import `substrate.predicate` outside `if TYPE_CHECKING:`.
- Only `_trigger.py` changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/trigger/_trigger.py`

### Steps

1. Confirm the anchors: `sed -n '3p;150p;153p;154p' src/substrate/trigger/_trigger.py` prints these four lines.

```text
"""Trigger declarations, firing policies, and typed evaluation context."""
FiringPolicy = Once | PerEvent | PerKey | WhileTrue
@dataclass(frozen=True)
class Trigger[E, In]:
```

   If it prints anything else, stop and report.

2. Replace lines 3–152 with the block below. Lines 3–152 are: the docstring; the imports, as card 715 leaves them; the NOTE comment, `Ctx` and `TriggerContext` (copied by card 716, quoted there); `TriggerId` and `always`; `Logical` through `FiringPolicy` (copied by card 717, quoted there); and the two blank lines after `FiringPolicy`. Line 153, `@dataclass(frozen=True)`, and everything after it stay.

   New lines 3 onward, up to and not including `@dataclass(frozen=True)`:

```python
"""Trigger: starts a Producer when an event of its kind arrives and its predicate holds."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from enum import StrEnum
from typing import TYPE_CHECKING, Any, NewType

from ..names import kebab
from ..producer import Producer
from ._context import Ctx
from ._firing_policy import Cooldown, FiringPolicy

if TYPE_CHECKING:
    from ..predicate import Predicate as Predicate


TriggerId = NewType("TriggerId", str)


def always(_c):  # type: ignore[no-untyped-def]
    return True


```

   The block ends with two blank lines, so `@dataclass(frozen=True)` follows `return True` after two blank lines.

### Content assertions

- `sh -c "! grep -qE '^class (Ctx|TriggerContext|Logical|WallClock|Once|PerEvent|PerKey|WhileTrue)|^(Cooldown|FiringPolicy) =|canonical_bytes|msgspec|overload|Mapping|ProducerRef' src/substrate/trigger/_trigger.py"` returns 0.
- `grep -c '^class Trigger\[E, In\]:$' src/substrate/trigger/_trigger.py` prints `1`.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.trigger as t, substrate.trigger._trigger as b; assert {n for n in vars(b) if not n.startswith('_') and n not in ('annotations', 'Callable', 'dataclass', 'StrEnum', 'TYPE_CHECKING', 'Any', 'NewType', 'kebab', 'Producer', 'Ctx', 'Cooldown', 'FiringPolicy')} == {'TriggerId', 'always', 'Trigger'}; assert t.Trigger is b.Trigger and t.always is b.always; assert len(t.__all__) == 11"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/trigger/_trigger.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/trigger/_trigger.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/trigger/_trigger.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests research/tests --collect-only -q`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel tests/library tests/topology tests/test_public_api.py -q`

## observation contract

- `uv run --locked --extra dev --python 3.12 python -m pytest "tests/kernel/test_typed_topology.py::test_trigger_import_orders_and_exports" -q` returns 0 with 4 passed.
- No record changes by design: `Trigger.id` is computed by the same code. Conformance and the run records run at the pass close (checklist G).

## done criteria

The Trigger part is `__init__.py`, `_trigger.py`, `_context.py` and `_firing_policy.py`, one concern each, and every command above returns 0.

## notes

- Deck `DECK-layout-parts.md`, part Trigger. Line arithmetic: card 715 removes 14 lines (24–37 of `61e620a5`'s `trigger.py`: the blank line before `__all__` and the block), so `FiringPolicy` moves from line 164 to 150 and `@dataclass(frozen=True)` from 167 to 153; the edits at the end of the file in card 715 do not move them.
- `Ctx`, `Cooldown` and `FiringPolicy` are used only in annotations, which ruff counts as uses under `from __future__ import annotations` (ruff 0.15.17 probe, recorded in the deck inventory).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 1 file, one concept.
