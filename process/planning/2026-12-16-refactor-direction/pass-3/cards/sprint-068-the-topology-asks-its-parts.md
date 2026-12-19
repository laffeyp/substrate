---
id: 068
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 068 — the Topology asks its parts

## scope

`topology/definition.py` takes from each part what the part now gives: `view.for_new_run()`, `event_types` and `kinds` of a Trigger and a Route, `body_for_run()` and `export_map` of a Producer. It reads no private member and tests no part's type. A registered View is now the View itself, whose `value()` is already typed, so `Ctx` in `trigger/context.py` returns it without decoding it again.

## prerequisites

- 010 (changes `topology/definition.py`)
- 063 (adds `body_for_run` and `export_map`)
- 065 (makes `view.definition.View` the one class, and moves `test_joins.py` off `make()`)
- 066 (adds `event_types` and `kinds`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/topology/definition.py`
- `src/substrate/topology/registration.py`
- `src/substrate/trigger/context.py`
- `src/substrate/view/view.py`
- `src/substrate/producer/producer.py`
- `src/substrate/producer/embedded.py`
- `src/substrate/route/route.py`
- `src/substrate/trigger/definition.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- A Predicate and an input builder read the same value from `ctx[view]` as before.
- `describe` gives the same `TopologyManifest`, and the run records do not change.
- A state factory that raises still becomes a `RegistrationError` that names the kind.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/topology/definition.py`
- `src/substrate/trigger/context.py`

### Edits

Line numbers of `topology/definition.py` are those of the file as card 010 leaves it, before this card's edits.

**`src/substrate/topology/definition.py`**, line 7. Old:

```python
from collections.abc import AsyncIterable, Callable
```

New:

```python
from collections.abc import AsyncIterator, Callable
```

**`src/substrate/topology/definition.py`**, line 24. Old:

```python
from ..producer.definition import EmbeddedShape, Producer as _Producer
```

New:

```python
from ..producer.producer import Producer as _Producer
```

**`src/substrate/topology/definition.py`**, line 36. Old:

```python
from ..view.definition import View as _View
```

New:

```python
from ..view.view import View as _View
```

**`src/substrate/topology/definition.py`**, lines 94–103. Old:

```python
            for k in t._on_kinds:
                if k.__name__ not in emitted:
                    raise ValueError(
                        f"trigger {t.id}: no producer emits {k.__name__} "
                        f"(declare it in Topology(external=...) if it arrives from outside)"
                    )
        for r in self.routes:
            for k in r._on_kinds:
                if k.__name__ not in emitted:
                    raise ValueError(f"route {r.id}: no producer emits {k.__name__}")
```

New:

```python
            for k in t.event_types:
                if k.__name__ not in emitted:
                    raise ValueError(
                        f"trigger {t.id}: no producer emits {k.__name__} "
                        f"(declare it in Topology(external=...) if it arrives from outside)"
                    )
        for r in self.routes:
            for k in r.event_types:
                if k.__name__ not in emitted:
                    raise ValueError(f"route {r.id}: no producer emits {k.__name__}")
```

**`src/substrate/topology/definition.py`**, line 138. Old:

```python
            view = v.make()
```

New:

```python
            view = v.for_new_run()
```

**`src/substrate/topology/definition.py`**, lines 147–158. Old:

```python
        for r in self.routes:
            subscription = _Subscription(kinds=_subscribed_kinds(r))
            if subscription.is_empty():
                raise RegistrationError(f'route "{r.id}": subscription is empty.')
            reg.routes.append(
                RouteReg(
                    r.id,
                    subscription,
                    r.into.wire_name,
                    _lower_transform(r.transform, r._on_kinds[0]),
                )
            )
```

New:

```python
        for r in self.routes:
            subscription = _Subscription(kinds=r.kinds)
            if subscription.is_empty():
                raise RegistrationError(f'route "{r.id}": subscription is empty.')
            reg.routes.append(
                RouteReg(
                    r.id,
                    subscription,
                    r.into.wire_name,
                    _lower_transform(r.transform, r.event_types[0]),
                )
            )
```

**`src/substrate/topology/definition.py`**, lines 173–187. Old:

```python
def _subscribed_kinds(part: _Trigger[Any, Any] | _Route[Any, Any]) -> frozenset[str]:
    return frozenset(recorded_kind(event_type) for event_type in part._on_kinds)


def _firing_policy(trigger: _Trigger[Any, Any]) -> FiringPolicy:
    return trigger.policy or _PerEvent()


def _describe_trigger(trigger: _Trigger[Any, Any]) -> TriggerManifest:
    return TriggerManifest(
        id=trigger.id,
        subscription=sorted(_subscribed_kinds(trigger)),
        firing_policy=type(_firing_policy(trigger)).__name__,
        starts=trigger.start.kind,
    )
```

New:

```python
def _firing_policy(trigger: _Trigger[Any, Any]) -> FiringPolicy:
    return trigger.policy or _PerEvent()


def _describe_trigger(trigger: _Trigger[Any, Any]) -> TriggerManifest:
    return TriggerManifest(
        id=trigger.id,
        subscription=sorted(trigger.kinds),
        firing_policy=type(_firing_policy(trigger)).__name__,
        starts=trigger.start.kind,
    )
```

**`src/substrate/topology/definition.py`**, lines 201–206, in `_describe_producer`. Old:

```python
        fingerprint=Fingerprint(
            qualname=registered.factory.__qualname__,
            author_version=producer.author_version,
        ),
        export_map=_export_map(producer),
    )
```

New:

```python
        fingerprint=Fingerprint(
            qualname=registered.factory.__qualname__,
            author_version=producer.author_version,
        ),
        export_map=producer.export_map,
    )
```

**`src/substrate/topology/definition.py`**, line 222, in `_trigger_reg`. Old:

```python
    subscription = _Subscription(kinds=_subscribed_kinds(trigger))
```

New:

```python
    subscription = _Subscription(kinds=trigger.kinds)
```

**`src/substrate/topology/definition.py`**, line 234, in `_trigger_reg`. Old:

```python
        on=trigger._on_kinds[0],
```

New:

```python
        on=trigger.event_types[0],
```

**`src/substrate/topology/definition.py`**, lines 252–269. Old:

```python
def _build_body(producer: _Producer[Any, Any]) -> Callable[..., AsyncIterable[Any]]:
    if producer.state is not None:
        try:
            return producer.state()
        except Exception as exc:  # noqa: BLE001 — author code can raise anything; Producer kinds that fail construction become a RegistrationError naming the kind
            raise RegistrationError(
                f'producer_kind "{producer.kind}": its factory raised when built ({_describe_error(exc)}); a factory '
                "returns the Producer's start callable and must build without side effects"
            ) from exc
    if isinstance(producer, EmbeddedShape):
        return producer.start()
    return producer.body


def _export_map(producer: _Producer[Any, Any]) -> dict[str, str] | None:
    if producer.state is None and isinstance(producer, EmbeddedShape):
        return dict(producer.export_map)
    return None
```

New:

```python
def _build_body(producer: _Producer[Any, Any]) -> Callable[..., AsyncIterator[Any]]:
    try:
        return producer.body_for_run()
    except Exception as exc:  # noqa: BLE001 — author code can raise anything; Producer kinds that fail construction become a RegistrationError naming the kind
        raise RegistrationError(
            f'producer_kind "{producer.kind}": its factory raised when built ({_describe_error(exc)}); a factory '
            "returns the Producer's start callable and must build without side effects"
        ) from exc
```

**`src/substrate/topology/definition.py`**, line 306, in `_producer_kind_reg`. Old:

```python
        export_map=_export_map(producer),
        budget=producer.budget,
```

New:

```python
        export_map=producer.export_map,
        budget=producer.budget,
```

**`src/substrate/trigger/context.py`**, line 16. Old:

```python
    from ..view.definition import View, ViewShape
```

New:

```python
    from ..view.view import View, ViewShape
```

**`src/substrate/trigger/context.py`**, line 54, the end of the file. Old:

```python
        return key.decode(self._views[key.wire_name].value())
```

New:

```python
        return self._views[key.wire_name].value()
```

### Content assertions

- `sh -c '! grep -nE "_on_kinds|_export_map\(|_subscribed_kinds|EmbeddedShape|\.make\(" src/substrate/topology/definition.py'`
- `uv run --locked --extra dev --python 3.12 ruff check --select SLF001 src/substrate/topology/definition.py src/substrate/trigger/context.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/topology/definition.py src/substrate/trigger/context.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/topology/definition.py src/substrate/trigger/context.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/topology tests/producer tests/route tests/view tests/runtime tests/record tests/topologies tests/cli tests/test_structure.py` returns 0

## observation contract

None beyond the tests; the runs under `tests/runtime` and `tests/record` read Views, fire Triggers and embed runs.

## rules

- 11: the Topology knows its parts by what they give, and no longer how a View builds its projection.
- 13: asking the part takes the place of `isinstance(producer, EmbeddedShape)`.
- 16: a View's value is typed once, by the View.

## done criteria

`topology/definition.py` reads no private member of a part, and `ctx[view]` gives the View's own value.

## notes

The two files change together because a registered View already gives a decoded value: with one change and not the other, `Ctx` would decode twice or not at all.

An `Embedded` given a `state` would have had its factory called and no export map; it now runs its inner Topology and keeps the map. Nothing in either repository builds one: `Embedded.of` takes no `state`.

`Ctx` still types its Views as `ViewShape`, because the Bus passes `Registration.views`, which is so typed; both go with the group `run`. In substrate-ui, `scripts/gen_kinds.py:72` reads `reg.views.values()` for their `subscription`, which a View gives.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
