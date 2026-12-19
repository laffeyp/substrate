---
id: 153
status: pending
phase: 3
pass_kind: functional
---

# Sprint 153 — a Topology without an initial Producer can be declared, and cannot run

## scope

A `Topology` with no initial Producer is a legal declaration: it is a part for another Topology, as a `Fragment` is today. Whether its Triggers and Routes are connected is asked only of a Topology that can run. `validate()` and `to_registration()` refuse one without an initial Producer, so a run and `substrate validate` still say so before anything starts. `to_registration()` asks `validate()` and loses its own copies of the refusals.

## prerequisites

- 074 (changes `test_typed_topology.py`)
- 132 (adds `validate`)
- 138 (changes `__post_init__`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/PLAN-2026-12-16-refactor-direction-r4.md`, pass 3, the row "Topologies composing with Topologies"
- `src/substrate/topology/topology.py`
- `src/substrate/examples/conversation/engine.py`, `instrument`
- `src/substrate/topologies/best_of_n/topology.py`
- `tests/topology/test_typed_topology.py`

## signal contract

### Emits

- none — no run changes

### Consumes

- the files under `context_files`

### Invariants

- Two Producers of one kind, two Triggers of one id and two Routes of one id are refused in every Topology.
- A Topology with an initial Producer is refused for the same reasons, at the same time and with the same texts as before.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/topology/topology.py`
- `tests/topology/test_typed_topology.py`

### Edits

**`src/substrate/topology/topology.py`**, `__post_init__`, as cards 068 and 138 leave it. Old:

```python
        emitted = {e.__name__ for p in self.producers for e in p.emits}
        emitted |= {x.__name__ for x in self.external}
        ids = [t.id for t in self.triggers]
        if len(set(ids)) != len(ids):
            raise ValueError(f"two Triggers derive one id; name their `when` functions: {ids}")
        route_ids = [r.id for r in self.routes]
        if len(set(route_ids)) != len(route_ids):
            raise ValueError(f"two Routes derive one id; name them: {route_ids}")
        for t in self.triggers:
```

New:

```python
        ids = [t.id for t in self.triggers]
        if len(set(ids)) != len(ids):
            raise ValueError(f"two Triggers derive one id; name their `when` functions: {ids}")
        route_ids = [r.id for r in self.routes]
        if len(set(route_ids)) != len(route_ids):
            raise ValueError(f"two Routes derive one id; name them: {route_ids}")
        if self.initial:
            self._refuse_unconnected()
        bus = Bus(self.producers, self.views, self.triggers, self.routes)
        object.__setattr__(self, "bus", bus)

    def _refuse_unconnected(self) -> None:
        emitted = {e.__name__ for p in self.producers for e in p.emits}
        emitted |= {x.__name__ for x in self.external}
        for t in self.triggers:
```

**`src/substrate/topology/topology.py`**, the end of what was `__post_init__`, as card 138 leaves it. Old:

```python
                    raise ValueError(f"route {r.id}: no producer emits {k.__name__}")
        if not self.initial:
            raise ValueError("topology has no initial producer (nothing to do)")
        bus = Bus(self.producers, self.views, self.triggers, self.routes)
        object.__setattr__(self, "bus", bus)
```

New:

```python
                    raise ValueError(f"route {r.id}: no producer emits {k.__name__}")
```

**`src/substrate/topology/topology.py`**, the beginning of `validate`, as card 132 writes it. Old:

```python
    def validate(self) -> None:
        for producer in self.producers:
```

New:

```python
    def validate(self) -> None:
        if not self.initial:
            raise RegistrationError("topology has no initial producer (nothing to do)")
        for producer in self.producers:
```

**`src/substrate/topology/topology.py`**, the beginning of `to_registration`. Old:

```python
    def to_registration(self) -> Registration:
        reg = Registration()
```

New:

```python
    def to_registration(self) -> Registration:
        self.validate()
        reg = Registration()
```

**`src/substrate/topology/topology.py`**, the Views in `to_registration`, as card 068 writes them. Old:

```python
            view = v.for_new_run()
            if view.subscription.is_empty():
                raise RegistrationError(
                    f'view "{v.wire_name}": subscription is empty; subscribe to a kind/producer '
                    f"(both empty is never an implicit subscribe-to-everything)."
                )
            reg.views[v.wire_name] = view
```

New:

```python
            reg.views[v.wire_name] = v.for_new_run()
```

**`src/substrate/topology/topology.py`**, the Routes in `to_registration`, as card 068 writes them. Old:

```python
            subscription = _Subscription(kinds=r.kinds)
            if subscription.is_empty():
                raise RegistrationError(f'route "{r.id}": subscription is empty.')
            reg.routes.append(
                RouteReg(
                    r.id,
                    subscription,
```

New:

```python
            reg.routes.append(
                RouteReg(
                    r.id,
                    _Subscription(kinds=r.kinds),
```

**`src/substrate/topology/topology.py`**, the end of `to_registration`. Old:

```python
        for treg in reg.triggers:
            if treg.starts not in reg.producer_kinds:
                raise RegistrationError(
                    f'trigger "{treg.id}": starts="{treg.starts}" — unknown Producer kind.'
                )
        for init in reg.initials:
            if init.kind not in reg.producer_kinds:
                raise RegistrationError(f'initial "{init.kind}" — unknown Producer kind.')
        return reg
```

New:

```python
        return reg
```

**`src/substrate/topology/topology.py`**, the beginning of `_trigger_reg`, as card 132 leaves it. Old:

```python
    subscription = _Subscription(kinds=trigger.kinds)
    if subscription.is_empty():
        raise RegistrationError(
            f'trigger "{trigger.id}": subscription is empty; subscribe to a kind/producer.'
        )
    return TriggerReg(
        id=trigger.id,
        subscription=subscription,
```

New:

```python
    return TriggerReg(
        id=trigger.id,
        subscription=_Subscription(kinds=trigger.kinds),
```

**`src/substrate/topology/topology.py`**, the beginning of `_producer_kind_reg`, as card 132 writes it. Old:

```python
    _refuse_unless_registrable(producer)
    body = _build_body(producer)
```

New:

```python
    body = _build_body(producer)
```

**`tests/topology/test_typed_topology.py`**, the imports at lines 16–18. Old:

```python
from msgspec import Struct

from substrate.record.record_reader import read_record
```

New:

```python
from msgspec import Struct

from substrate.exceptions import RegistrationError
from substrate.record.record_reader import read_record
```

**`tests/topology/test_typed_topology.py`**, the end of `test_constructor_refuses_malformed_declarations`. Old:

```python
    with pytest.raises(ValueError, match="no initial"):
        Topology(producers=decl.producers, views=decl.views, triggers=decl.triggers)
```

New:

```python


def test_a_topology_without_an_initial_producer_is_a_part_and_cannot_run() -> None:
    decl = ensemble_declared("q", members=_members(), judge=_judge(), quorum=3)

    part = Topology(views=decl.views, triggers=decl.triggers)

    with pytest.raises(RegistrationError, match="no initial"):
        part.validate()
```

**`src/substrate/topology/topology.py`**, the first field. Old:

```python
    producers: tuple[_Producer[Any, Any], ...]
    views: tuple[_View[Any], ...] = ()
    triggers: tuple[_Trigger[Any, Any], ...] = ()
    routes: tuple[_Route[Any, Any], ...] = ()
    initial: tuple[Initial[Any], ...] = ()
```

New:

```python
    producers: tuple[_Producer[Any, Any], ...] = ()
    views: tuple[_View[Any], ...] = ()
    triggers: tuple[_Trigger[Any, Any], ...] = ()
    routes: tuple[_Route[Any, Any], ...] = ()
    initial: tuple[Initial[Any], ...] = ()
```

### Content assertions

- `sh -c 'test "$(grep -c "no initial producer" src/substrate/topology/topology.py)" -eq 1'`
- `sh -c 'test "$(grep -c "object.__setattr__" src/substrate/topology/topology.py)" -eq 1'`
- `sh -c 'test "$(grep -c "subscription is empty" src/substrate/topology/topology.py)" -eq 3'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/topology/topology.py tests/topology/test_typed_topology.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/topology/topology.py tests/topology/test_typed_topology.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/topology tests/producer tests/runtime tests/topologies tests/examples tests/cli tests/test_structure.py` returns 0

## observation contract

### Expected log substrings

- `substrate validate` on a Topology without an initial Producer writes `[FAIL] RegistrationError: topology has no initial producer (nothing to do)` and returns 64, where the module that declares it failed to load before.

## rules

- 11, 12: each refusal of a run is written once, in what `validate` calls; the copies that could no longer run go.
- 14: the bad cases of every Topology are refused first, then those of one that can run.
- 19: what cannot run is refused before its record is opened.

## done criteria

A Topology can hold an instrument that listens to another Topology's events, and no such part can be run alone.

## notes

This is the first half of comment 4: "we can just pass arount the Topology itself instead of this indirection." A Fragment has no initial Producer, and an instrument of `examples/conversation/engine.py` has Triggers on events that only the conversation emits, so a Topology that takes its place has to allow both.

**A refusal moves, by design.** The last two lines of `test_constructor_refuses_malformed_declarations` asked that the constructor refuse a Topology without an initial Producer. The check stays, with its words, in a test of its own: what refuses is `validate`, and the error is the one every other refusal of a run has. No check is lost (C12).

The refusal of a Trigger that starts an unknown Producer has no line in `validate`, because the constructor refuses it in every Topology that has an initial Producer.

Both `Fragment` and `Topology` now have defaults for every part. Pass 6 removes `Fragment`.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept.
