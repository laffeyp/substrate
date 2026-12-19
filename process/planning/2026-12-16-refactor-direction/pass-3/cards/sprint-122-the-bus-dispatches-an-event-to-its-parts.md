---
id: 122
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 122 — the Bus has its dispatch from an event to the parts it reaches

## scope

`bus/dispatch.py` is created and holds `Dispatch`, built from the parts themselves: each View, Trigger or Route by the kinds it listens to, a View also by its Producers. `parts_reached_by(event)` gives the parts, each once, in their declared order. `tests/bus/test_dispatch.py` covers it. The old `runtime/subscription_index.py` stays until nothing uses it.

## prerequisites

- 121 (gives a View `kinds` and `producers`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/PLAN-2026-12-16-refactor-direction-r4.md`, pass 3, the row of `SubscriptionIndex`
- `docs/specs/technical_spec/draft6.md`, §6.5
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, the target tree
- `src/substrate/runtime/subscription_index.py`
- `tests/runtime/test_subscription_index.py`

## signal contract

### Emits

- none — no run uses the new class until card 134

### Consumes

- the files under `context_files`

### Invariants

- A lookup reads the kind, the Producer kind and the Producer instance, as `SubscriptionIndex.select` does.

## artifact contract

### Files created

- `src/substrate/bus/dispatch.py`
- `tests/bus/test_dispatch.py`

### Files modified

- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, one line of the tree

### Edits

**`src/substrate/bus/dispatch.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Dispatch, which finds the Views, Triggers or Routes that an event reaches."""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Callable, Iterable
from typing import Protocol

from ..event import Event


class Listener(Protocol):
    @property
    def kinds(self) -> frozenset[str]: ...


def _no_producers(_part: object) -> frozenset[str]:
    return frozenset()


def _positions(names_by_part: Iterable[frozenset[str]]) -> dict[str, list[int]]:
    positions: defaultdict[str, list[int]] = defaultdict(list)
    for position, names in enumerate(names_by_part):
        for name in names:
            positions[name].append(position)
    return positions


class Dispatch[Part: Listener]:
    def __init__(
        self,
        parts: Iterable[Part],
        producers_of: Callable[[Part], frozenset[str]] = _no_producers,
    ) -> None:
        self._parts = tuple(parts)
        self._by_kind = _positions(part.kinds for part in self._parts)
        self._by_producer = _positions(producers_of(part) for part in self._parts)

    def parts_reached_by(self, event: Event) -> list[Part]:
        reached = set(self._by_kind.get(event.kind, ()))
        if event.producer is not None:
            reached.update(self._by_producer.get(event.producer.kind, ()))
            reached.update(self._by_producer.get(event.producer.instance, ()))
        return [self._parts[position] for position in sorted(reached)]
```

**`tests/bus/test_dispatch.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests which parts an event reaches: by kind, by Producer, each once and in declared order."""

from dataclasses import dataclass

import pytest

from substrate.bus.dispatch import Dispatch
from substrate.event import Event, ProducerRef


@dataclass(frozen=True)
class _Part:
    name: str
    kinds: frozenset[str] = frozenset()
    producers: frozenset[str] = frozenset()


_PARTS = (
    _Part("letters", kinds=frozenset({"Alpha", "Beta", "Gamma"})),
    _Part("alpha", kinds=frozenset({"Alpha"})),
    _Part("alpha-again", kinds=frozenset({"Alpha"})),
    _Part("worker", producers=frozenset({"worker"})),
    _Part("instance", producers=frozenset({"01INSTANCE"})),
    _Part("alpha-worker", kinds=frozenset({"Alpha"}), producers=frozenset({"worker"})),
    _Part("beta-worker", kinds=frozenset({"Beta"}), producers=frozenset({"worker"})),
)
_ALL_NAMES = [part.name for part in _PARTS]
_WORKER = ProducerRef(kind="worker", instance="01OTHER")
_NAMED_WORKER = ProducerRef(kind="worker", instance="01INSTANCE")
_IDLE = ProducerRef(kind="idle", instance="01OTHER")
_NAMED_IDLE = ProducerRef(kind="idle", instance="01INSTANCE")


def _event(kind, producer=None):
    return Event(seq=1, kind=kind, schema=f"{kind}@1", producer=producer, t=0.0, payload={})


@pytest.mark.parametrize(
    ("event", "names"),
    [
        (_event("Alpha"), ["letters", "alpha", "alpha-again", "alpha-worker"]),
        (_event("Beta"), ["letters", "beta-worker"]),
        (_event("Gamma"), ["letters"]),
        (_event("Other"), []),
        (_event("Alpha", _NAMED_WORKER), _ALL_NAMES),
        (_event("Alpha", _WORKER), [name for name in _ALL_NAMES if name != "instance"]),
        (_event("Beta", _WORKER), ["letters", "worker", "alpha-worker", "beta-worker"]),
        (_event("Gamma", _NAMED_IDLE), ["letters", "instance"]),
        (_event("Other", _IDLE), []),
        (_event("Other", _NAMED_WORKER), ["worker", "instance", "alpha-worker", "beta-worker"]),
    ],
)
def test_an_event_reaches_each_part_that_listens_once_in_declared_order(event, names):
    dispatch = Dispatch(_PARTS, producers_of=lambda part: part.producers)

    assert [part.name for part in dispatch.parts_reached_by(event)] == names


def test_parts_that_listen_to_kinds_alone_are_not_reached_by_producer():
    dispatch = Dispatch(_PARTS)

    assert dispatch.parts_reached_by(_event("Other", _WORKER)) == []


def test_no_parts_are_reached_when_there_are_none():
    assert Dispatch([]).parts_reached_by(_event("Alpha")) == []
```

**`process/planning/2026-12-16-refactor-direction/FORM-substrate.md`**, in the target tree. Old:

```
    bus.py
    exceptions.py
  view/
```

New:

```
    bus.py
    dispatch.py
    exceptions.py
  view/
```

### Content assertions

- `test -s src/substrate/bus/dispatch.py`
- `test -s tests/bus/test_dispatch.py`
- `sh -c '! grep -n "Subscription" src/substrate/bus/dispatch.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/bus/dispatch.py tests/bus/test_dispatch.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/bus/dispatch.py tests/bus/test_dispatch.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/bus tests/test_structure.py` returns 0

## observation contract

None beyond the tests; no run uses the class yet.

## rules

- 11: the Bus asks which parts an event reaches, and learns nothing of kinds, buckets or positions.
- 12: `defaultdict` groups the positions, and `set` with `sorted` joins them, in place of three loops.
- 17: "dispatch" is the plan's word, "its dispatch from an event to the Views, Triggers and Routes that receive it".
- 21: each test gives an event and reads the parts.

## done criteria

`Dispatch` gives the parts an event reaches, from the parts' own `kinds`.

## notes

This answers comment 8. The seven parts and the ten events are those of `tests/runtime/test_subscription_index.py`, in its order, and the parts each event reaches are written out, where that file computes them with a scan over `Subscription.matches`. That file goes with the old module in card 144, which gives the place of each of its cases.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files and one line of the form, one concept.
