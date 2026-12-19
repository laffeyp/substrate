---
id: 151
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 151 — a Trigger's context reads the Views and Slots of its own namespace

## scope

`Ctx` takes the namespace of the Trigger it is made for. `ctx[view]` and `ctx[slot]` then find the View or Slot that was given the same namespace, though the Trigger's functions still name the one they were written with. Without a namespace `Ctx` reads as before. `tests/trigger/test_context.py` covers it.

## prerequisites

- 068 (changes `trigger/context.py`)
- 064 (creates `view/view.py`)
- 128 (gives the staged messages a key for every declared Slot)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/PLAN-2026-12-16-refactor-direction-r4.md`, pass 3, the row "Topologies composing with Topologies"
- `src/substrate/trigger/context.py`
- `src/substrate/view/view.py`
- `src/substrate/route/route.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `Ctx(event, on, views, staged)` reads as before.

## artifact contract

### Files created

- `tests/trigger/test_context.py`

### Files modified

- `src/substrate/trigger/context.py`

### Edits

**`src/substrate/trigger/context.py`**, the constructor. Old:

```python
        views: Mapping[str, ViewShape],
        staged: Mapping[str, Any],
    ) -> None:
        self._event = event
        self._on = on
        self._views = views
        self._staged = staged
```

New:

```python
        views: Mapping[str, ViewShape],
        staged: Mapping[str, Any],
        namespace: str | None = None,
    ) -> None:
        self._event = event
        self._on = on
        self._views = views
        self._staged = staged
        self._namespace = namespace
```

**`src/substrate/trigger/context.py`**, the end of the file, as card 068 leaves it. Old:

```python
    def __getitem__(self, key: View[Any] | Slot[Any]) -> object:
        if isinstance(key, Slot):
            message = self._staged.get(key.wire_name)
            return None if message is None else key.decode(message)
        return self._views[key.wire_name].value()
```

New:

```python
    def __getitem__(self, key: View[Any] | Slot[Any]) -> object:
        if isinstance(key, Slot):
            message = self._staged.get(self._held_name(key.wire_name, self._staged))
            return None if message is None else key.decode(message)
        return self._views[self._held_name(key.wire_name, self._views)].value()

    def _held_name(self, wire_name: str, held: Mapping[str, Any]) -> str:
        own = f"{self._namespace}-{wire_name}"
        return own if self._namespace is not None and own in held else wire_name
```

**`tests/trigger/test_context.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests what a Trigger's context reads by View and by Slot, with and without a namespace."""

from dataclasses import replace

import pytest
from msgspec import Struct

from substrate.event import Event
from substrate.route import Slot
from substrate.trigger import Ctx
from substrate.view.standard import kind_count


class Draft(Struct, frozen=True):
    words: int


_DRAFT = Event(seq=4, kind="Draft", schema="Draft@1", producer=None, t=0.0, payload={"words": 9})
_DRAFTS = kind_count(Draft)
_LATEST = Slot(int, name="latest")


def _context(views, staged, namespace=None):
    return Ctx(_DRAFT, Draft, {view.wire_name: view for view in views}, staged, namespace)


def _counted(view, times):
    counted = view.for_new_run()
    for _ in range(times):
        counted.update(_DRAFT)
    return counted


def test_a_context_reads_the_event_the_views_and_the_slots():
    context = _context([_counted(_DRAFTS, 2)], {"latest": 9})

    assert context.event == Draft(words=9)
    assert (context[_DRAFTS], context[_LATEST]) == (2, 9)


def test_a_slot_with_nothing_staged_reads_as_none():
    assert _context([], {})[_LATEST] is None


@pytest.mark.parametrize(("namespace", "expected"), [("left", (3, 7)), ("right", (1, 9))])
def test_a_namespaced_context_reads_its_own_parts_and_else_the_shared_ones(namespace, expected):
    shared = _counted(_DRAFTS, 1)
    own = _counted(replace(_DRAFTS, namespace="left"), 3)
    context = _context([shared, own], {"latest": 9, "left-latest": 7}, namespace)

    assert (context[_DRAFTS], context[_LATEST]) == expected


def test_a_declared_slot_of_its_own_with_nothing_staged_hides_the_shared_one():
    context = _context([], {"latest": 9, "left-latest": None}, "left")

    assert context[_LATEST] is None
```

### Content assertions

- `test -s tests/trigger/test_context.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/trigger/context.py tests/trigger/test_context.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/trigger/context.py tests/trigger/test_context.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/trigger tests/topology/test_joins.py tests/test_structure.py` returns 0

## observation contract

None beyond the tests; no Trigger passes a namespace until card 152.

## rules

- 11: a Trigger's functions name a View or Slot, and the context knows which one the run holds.
- 21: each test makes a context and reads from it.

## done criteria

A context reads the part of its own namespace when the run declares one, and the shared part only when it does not.

## notes

A Trigger's `when` and `input` are closures over the View they were written with. `Fragment.namespaced` renames the View and leaves the closure, so a Trigger that reads a View it was namespaced with raises `KeyError` today. No caller in either repository namespaces a Fragment but one test, which reads no View. The plan puts `namespaced()` on the Topology, where it has to work.

**Which Slots a run declares** the context sees from the keys of `staged`. The open Bus of card 128 gives it a key for every Slot a Route of the run fills, with `None` until something is staged. So a Trigger whose own Slot is still empty reads `None`, and not the Slot of the same name outside its namespace. Card 154 tests it in a run.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
