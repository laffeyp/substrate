---
id: 073
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 073 — the Trigger is in `trigger/trigger.py` and takes a Predicate

## scope

`trigger/trigger.py` is created and holds what `trigger/definition.py` holds: `Trigger`, its firing policies and its cooldowns. The old module gives them from there. In the new module `when` is by default the Predicate `always`, the Trigger's id takes its qualifier from the Predicate's name, and `_on_kinds` is gone.

## prerequisites

- 061 (creates `producer/producer.py`)
- 066 (changes `trigger/definition.py`)
- 067 (creates `predicate/predicate.py`)
- 068 (the Topology no longer reads `_on_kinds`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, the target tree
- `src/substrate/trigger/definition.py`
- `src/substrate/trigger/context.py`
- `src/substrate/predicate/predicate.py`
- `tests/topology/test_typed_topology.py`
- `tests/topology/typed_topology_negatives.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- A Trigger whose `when` is a function, a bound method or a `lambda` has the id it had.
- A bare function is still taken as `when`.
- The run records do not change.

## artifact contract

### Files created

- `src/substrate/trigger/trigger.py`

### Files modified

- `src/substrate/trigger/definition.py`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, one line of the tree

### Edits

**`src/substrate/trigger/trigger.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Trigger, the firing policies that decide when it fires, and the cooldowns between firings."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from enum import StrEnum
from typing import Any, NewType

from msgspec import Struct

from ..encoding import canonical_bytes
from ..event import Event
from ..event.kinds import recorded_kind
from ..predicate.predicate import Predicate, always
from ..producer.producer import Producer
from ..utils import kebab
from .context import Ctx

TriggerId = NewType("TriggerId", str)


class Logical(Struct, frozen=True):
    appends: int = 0


class WallClock(Struct, frozen=True):
    seconds: float = 1.0


Cooldown = Logical | WallClock


class Once(Struct, frozen=True):
    def admit(
        self,
        event: Event,
        append_index: int,
        fired: set[int],
        seen: dict[int, set[bytes]],
        idx: int,
    ) -> tuple[bool, Any]:
        if idx in fired:
            return False, None
        fired.add(idx)
        return True, None


class PerEvent:
    def admit(
        self,
        event: Event,
        append_index: int,
        fired: set[int],
        seen: dict[int, set[bytes]],
        idx: int,
    ) -> tuple[bool, Any]:
        return True, None


class PerKey(Struct, frozen=True):
    fn: Callable[[Event], Any]

    def admit(
        self,
        event: Event,
        append_index: int,
        fired: set[int],
        seen: dict[int, set[bytes]],
        idx: int,
    ) -> tuple[bool, Any]:
        key = self.fn(event)
        canonical = canonical_bytes(key)
        seen_keys = seen.get(idx)
        if seen_keys is None:
            seen_keys = set()
            seen[idx] = seen_keys
        if canonical in seen_keys:
            return False, None
        seen_keys.add(canonical)
        return True, key


class WhileTrue:
    def __init__(self, cooldown: Cooldown | None = None) -> None:
        self.cooldown = cooldown or Logical(0)

    def admit(
        self,
        event: Event,
        append_index: int,
        fired: set[int],
        seen: dict[int, set[bytes]],
        idx: int,
    ) -> tuple[bool, Any]:
        return True, None


FiringPolicy = Once | PerEvent | PerKey | WhileTrue


@dataclass(frozen=True)
class Trigger[E, In]:
    on: type[E] | tuple[type[Any], ...]
    start: Producer[In, Any]
    input: Callable[[Ctx[E]], In]
    when: Callable[[Ctx[E]], bool] = always
    policy: FiringPolicy | None = None
    cooldown: Cooldown | None = None
    name: StrEnum | None = None
    namespace: str | None = None

    @property
    def event_types(self) -> tuple[type[Any], ...]:
        return self.on if isinstance(self.on, tuple) else (self.on,)

    @property
    def kinds(self) -> frozenset[str]:
        return frozenset(recorded_kind(event_type) for event_type in self.event_types)

    @property
    def id(self) -> TriggerId:
        if self.name is not None:
            base = self.name.value
        else:
            event = "-".join(kebab(event_type.__name__) for event_type in self.event_types)
            when = self.when if isinstance(self.when, Predicate) else Predicate(self.when)
            qualifier = "" if when.name is None else f"-{kebab(when.name)}"
            base = f"{self.start.kind}{qualifier}-on-{event}"
        return TriggerId(base if self.namespace is None else f"{self.namespace}-{base}")
```

**`src/substrate/trigger/definition.py`**, from line 3 to the end of the file, as card 066 leaves it. Old: every line from

```python
"""Trigger, the firing policies that decide when it fires, and the cooldowns between firings."""
```

to the last line,

```python
        return TriggerId(base if self.namespace is None else f"{self.namespace}-{base}")
```

New:

```python
"""The old path of `trigger/trigger.py`, deprecated and kept for the modules that import it."""

from .trigger import (
    Cooldown,
    FiringPolicy,
    Logical,
    Once,
    PerEvent,
    PerKey,
    Trigger,
    TriggerId,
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
    "TriggerId",
    "WallClock",
    "WhileTrue",
]
```

**`process/planning/2026-12-16-refactor-direction/FORM-substrate.md`**, in the target tree. Old:

```
  trigger/
    __init__.py
    context.py
    definition.py
```

New:

```
  trigger/
    __init__.py
    context.py
    definition.py
    trigger.py
```

### Content assertions

- `uv run --locked --extra dev --python 3.12 python -c "from substrate.trigger import definition as old, trigger as new; raise SystemExit(any(getattr(old, name) is not getattr(new, name) for name in old.__all__))"`
- `sh -c '! grep -nE "_on_kinds|type: ignore" src/substrate/trigger/trigger.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/trigger/trigger.py src/substrate/trigger/definition.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/trigger/trigger.py src/substrate/trigger/definition.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/topology tests/route tests/runtime tests/record tests/topologies tests/examples tests/test_structure.py` returns 0

## observation contract

None beyond the tests; the tests that compare Trigger ids with committed records read every derived id.

## rules

- 12: the policies and cooldowns move unchanged, and the Predicate gives its own name.
- 16: the word `always` no longer stands in the Trigger as a special case; the default Predicate has no name.
- 17: the module takes the name of what it holds.

## done criteria

`Trigger` is defined in `trigger/trigger.py`, and a Predicate's name goes into its id.

## notes

`when` is typed as a callable of the Trigger's `Ctx`, which a `Predicate` is. Typed so, `mypy` still reads the type of `c` inside a `lambda`, which `test_four_wiring_mistakes_rejected_by_mypy` holds it to. A bare function as `when` is the old form; `docs/api.md` marks it deprecated (card 078) and pass 6 removes it.

The builder replaces the whole of `definition.py` below the two licence lines; the file's text is moved above, so the card does not print it twice. A function that was itself named `always` had no qualifier; neither repository has one.

The policies' `admit` keeps its five parameters. They hold the state of every Trigger of a run at once; the group `run` folds `Firing` into the Trigger and gives each its own.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files and one line of the form, one concept.
