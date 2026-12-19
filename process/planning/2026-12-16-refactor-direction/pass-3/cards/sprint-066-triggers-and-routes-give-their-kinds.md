---
id: 066
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 066 — a Trigger and a Route give the kinds they listen to

## scope

`Trigger` and `Route` each gain two public properties over their own `on`: `event_types`, always a tuple, and `kinds`, the kinds those types are recorded under. The private `_on_kinds` stays in both, giving `event_types`, until the Topology has stopped reading it.

## prerequisites

- 009 (adds `recorded_kind`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/PLAN-2026-12-16-refactor-direction-r4.md`, pass 3, the row of `Subscription`
- `src/substrate/event/kinds.py`
- `src/substrate/trigger/definition.py`
- `src/substrate/route/route.py`
- `src/substrate/topology/definition.py`, every line that reads `_on_kinds`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The id of a Trigger and of a Route does not change.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/trigger/definition.py`
- `src/substrate/route/route.py`

### Edits

**`src/substrate/trigger/definition.py`**, line 16. Old:

```python
from ..event import Event
```

New:

```python
from ..event import Event
from ..event.kinds import recorded_kind
```

**`src/substrate/trigger/definition.py`**, lines 118–127 before the edit above. Old:

```python
    @property
    def _on_kinds(self) -> tuple[type[Any], ...]:
        return self.on if isinstance(self.on, tuple) else (self.on,)

    @property
    def id(self) -> TriggerId:
        if self.name is not None:
            base = self.name.value
        else:
            event = "-".join(kebab(k.__name__) for k in self._on_kinds)
```

New:

```python
    @property
    def event_types(self) -> tuple[type[Any], ...]:
        return self.on if isinstance(self.on, tuple) else (self.on,)

    @property
    def kinds(self) -> frozenset[str]:
        return frozenset(recorded_kind(event_type) for event_type in self.event_types)

    @property
    def _on_kinds(self) -> tuple[type[Any], ...]:
        return self.event_types

    @property
    def id(self) -> TriggerId:
        if self.name is not None:
            base = self.name.value
        else:
            event = "-".join(kebab(event_type.__name__) for event_type in self.event_types)
```

**`src/substrate/route/route.py`**, line 13. Old:

```python
from ..utils import kebab
```

New:

```python
from ..event.kinds import recorded_kind
from ..utils import kebab
```

**`src/substrate/route/route.py`**, lines 41–50 before the edit above. Old:

```python
    @property
    def _on_kinds(self) -> tuple[type[Any], ...]:
        return self.on if isinstance(self.on, tuple) else (self.on,)

    @property
    def id(self) -> RouteId:
        if self.name is not None:
            base = self.name
        else:
            event = "-".join(kebab(k.__name__) for k in self._on_kinds)
```

New:

```python
    @property
    def event_types(self) -> tuple[type[Any], ...]:
        return self.on if isinstance(self.on, tuple) else (self.on,)

    @property
    def kinds(self) -> frozenset[str]:
        return frozenset(recorded_kind(event_type) for event_type in self.event_types)

    @property
    def _on_kinds(self) -> tuple[type[Any], ...]:
        return self.event_types

    @property
    def id(self) -> RouteId:
        if self.name is not None:
            base = self.name
        else:
            event = "-".join(kebab(event_type.__name__) for event_type in self.event_types)
```

### Content assertions

- `uv run --locked --extra dev --python 3.12 python -c "from substrate import PRODUCER_FAILED, ProducerFailed, Route, Slot; r = Route(on=(ProducerFailed, int), into=Slot(int), transform=lambda event: 0); raise SystemExit(r.event_types != (ProducerFailed, int) or r.kinds != {PRODUCER_FAILED, 'int'})"`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/trigger/definition.py src/substrate/route/route.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/trigger/definition.py src/substrate/route/route.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/topology tests/route tests/test_structure.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 11: what a Trigger listens to is its own `on`, and it says so itself.
- 12: both use the existing `recorded_kind`.
- 17: `_on_kinds` held types, not kinds; the two new names say which is which.

## done criteria

A Trigger and a Route answer `event_types` and `kinds`.

## notes

Card 073 drops `_on_kinds` from the Trigger and card 077 from the Route. `kinds` is what the group `run` indexes in place of a `Subscription`.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
