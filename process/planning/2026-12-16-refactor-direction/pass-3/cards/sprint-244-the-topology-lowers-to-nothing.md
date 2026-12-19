---
id: 244
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 244 — the Topology no longer makes a Registration

## scope

`topology/topology.py` loses `to_registration()`, `describe(registration)` and the four functions that only they call: `_producer_kind_reg`, `_trigger_reg`, `_fixed_factory` and `_lower_transform`. It no longer imports `topology/registration.py`. `tests/topology/test_to_registration.py`, which tests the method, goes with it; the notes give the place of each of its cases.

## prerequisites

- 132 (adds `tests/topology/test_validate.py`)
- 154 (the last card that changes `topology/topology.py`)
- 213 to 222 (move the callers in substrate)
- 237 to 243 (move the callers in `../substrate-ui`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/PLAN-2026-12-16-refactor-direction-r4.md`, pass 3, the row of `Registration`
- `src/substrate/topology/topology.py`
- `tests/topology/test_to_registration.py`
- `tests/topology/test_declaration_state_shared.py`, `test_describe.py` and `test_validate.py`
- `tests/producer/test_composition.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `validate()`, `bodies_for_run()` and `manifest(bodies)` do not change, and no run does.
- Each case of the removed test is a case of a test that stays.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/topology/topology.py`

### Files removed

- `tests/topology/test_to_registration.py`

### Edits

`git rm tests/topology/test_to_registration.py`

Every old block is quoted as card 154 leaves the file.

**`src/substrate/topology/topology.py`**, line 3. Old:

```python
"""Topology, Initial and Fragment: a run's declaration, its Registration and its description."""
```

New:

```python
"""Topology, Initial and Fragment: a run's declaration, its checks, its description and its run."""
```

**`src/substrate/topology/topology.py`**, the first import. Old:

```python
from collections.abc import Callable, Mapping
```

New:

```python
from collections.abc import Mapping
```

**`src/substrate/topology/topology.py`**, the first imports of the package. Old:

```python
from ..bus import Bus
from ..event import Event, Subscription as _Subscription
from ..event.kinds import RESERVED_PREFIX, is_reserved as _is_reserved, recorded_kind
```

New:

```python
from ..bus import Bus
from ..event.kinds import RESERVED_PREFIX, is_reserved as _is_reserved
```

**`src/substrate/topology/topology.py`**, the last imports. Old:

```python
from ..view.view import View as _View
from .registration import InitialReg, ProducerKindReg, Registration, RouteReg, TriggerReg
from .run_result import RunResult
```

New:

```python
from ..view.view import View as _View
from .run_result import RunResult
```

**`src/substrate/topology/topology.py`**, `describe`. Old:

```python
    def describe(self, registration: Registration) -> TopologyManifest:
        return self.manifest(
            {kind: registered.factory() for kind, registered in registration.producer_kinds.items()}
        )

    def manifest(self, bodies: Mapping[str, Body[Any, Any]]) -> TopologyManifest:
```

New:

```python
    def manifest(self, bodies: Mapping[str, Body[Any, Any]]) -> TopologyManifest:
```

**`src/substrate/topology/topology.py`**, `to_registration`, with the end of `manifest` before it. Old:

```python
            initial_producers=[i.producer.kind for i in self.initial],
        )

    def to_registration(self) -> Registration:
        self.validate()
        reg = Registration()
        for p in self.producers:
            reg.producer_kinds[p.kind] = _producer_kind_reg(p)
        for i in self.initial:
            reg.initials.append(InitialReg(i.producer.kind, i.input))
        for v in self.views:
            reg.views[v.wire_name] = v.for_new_run()
        reg.triggers.extend(_trigger_reg(t) for t in self.triggers)
        reg.has_wall_clock_cooldown = self.has_wall_clock_cooldown
        for r in self.routes:
            reg.routes.append(
                RouteReg(
                    r.id,
                    _Subscription(kinds=r.kinds),
                    r.into.wire_name,
                    _lower_transform(r.transform, r.event_types[0]),
                )
            )
        reg.external_kinds = frozenset(recorded_kind(x) for x in self.external)
        reg.baseline.update(self.baseline)
        reg.termination = self.termination_policy
        return reg
```

New:

```python
            initial_producers=[i.producer.kind for i in self.initial],
        )
```

**`src/substrate/topology/topology.py`**, `_trigger_reg` and `_fixed_factory`. Old:

```python
def _trigger_reg(trigger: _Trigger[Any, Any]) -> TriggerReg:
    return TriggerReg(
        id=trigger.id,
        subscription=_Subscription(kinds=trigger.kinds),
        on=trigger.event_types[0],
        predicate=trigger.when,
        starts=trigger.start.kind,
        input_builder=trigger.input,
        policy=trigger.firing_policy,
        cooldown=trigger.effective_cooldown,
    )


def _fixed_factory[T](body: T) -> Callable[[], T]:

    def _factory() -> T:
        return body

    _factory.__qualname__ = getattr(body, "__qualname__", _factory.__qualname__)
    return _factory


def _build_body(producer: _Producer[Any, Any]) -> Body[Any, Any]:
```

New:

```python
def _build_body(producer: _Producer[Any, Any]) -> Body[Any, Any]:
```

**`src/substrate/topology/topology.py`**, `_producer_kind_reg` and `_lower_transform`, with the end of `_refuse_unless_registrable` before them, to the end of the file. Old:

```python
    for schema in producer.emits:
        _refuse_unless_event_schema(kind, schema)


def _producer_kind_reg(producer: _Producer[Any, Any]) -> ProducerKindReg:
    body = _build_body(producer)
    return ProducerKindReg(
        kind=str(producer.kind),
        schemas={schema.__name__: (schema, producer.schema_version) for schema in producer.emits},
        factory=_fixed_factory(body),
        deterministic=producer.deterministic,
        author_version=producer.author_version,
        export_map=producer.export_map,
        budget=producer.budget,
    )


def _lower_transform[E, S](transform: Callable[[E], S], on: type[E]) -> Callable[[Event], S]:

    def call(event: Event) -> S:
        return transform(_msgspec.convert(event.payload, on))

    return call
```

New:

```python
    for schema in producer.emits:
        _refuse_unless_event_schema(kind, schema)
```

### Content assertions

- `sh -c '! grep -nE "to_registration|def describe|KindReg|TriggerReg|RouteReg|InitialReg|_Subscription|_fixed_factory|_lower_transform" src/substrate/topology/topology.py'`
- `sh -c '! git grep -n "to_registration" -- src tests research scripts'`
- `sh -c '! git -C ../substrate-ui grep -n "to_registration" -- "*.py" ":(exclude)_deprecated" ":(exclude)process"'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/topology/topology.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/topology/topology.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/topology tests/producer tests/runtime tests/cli research/tests/swebench tests/test_structure.py` returns 0

## observation contract

None; the card removes code that nothing calls.

## rules

- 11: code nobody uses is deleted.
- 16: the Topology's parts are stated once, in the Topology.

## done criteria

Nothing makes a `Registration`.

## notes

The removed test is named for the method and reads what it returned, so it goes with it (C12). Its cases and their places:

| Case of the removed file | Place |
| --- | --- |
| `test_stateful_factory_hands_back_one_body_per_run`: one body within a run | `test_state_body_is_shared_across_firings_within_one_run` in `tests/topology/test_declaration_state_shared.py` |
| the same test: another body for another run | `test_state_body_is_fresh_across_runs` in the same file, and `test_each_run_gets_its_own_body_of_a_producer_with_state` in `tests/topology/test_validate.py` |
| `test_embedded_registration_carries_the_export_map` | `test_an_embedded_topology_is_described_with_its_exports` in `tests/topology/test_describe.py`, and `test_producer_kind_reads_the_export_map_from_the_declaration_not_a_built_factory` in `tests/producer/test_composition.py` |

This is comment 2: "there would be no registration layer". Every refusal of `to_registration()` is one of `validate()`, of `bodies_for_run()` or of the constructor: `validate()` names a View, Trigger or Route that listens to nothing and an initial Producer that is not declared; the constructor refuses a Trigger that starts an undeclared one.

The word stays in `RegistrationError` and in the function `_refuse_unless_registrable`. The plan does not rename the error, and the function says which Producer raises it.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
