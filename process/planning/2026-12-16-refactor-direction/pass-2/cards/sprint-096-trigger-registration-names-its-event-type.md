---
id: 096
status: pending
phase: 2
pass_kind: architecture
---

# Sprint 096 — a registered Trigger names the event type it decodes to

## scope

`TriggerReg` gains `on: type`. In `topology/definition.py` one function, `_trigger_reg`, registers a Trigger and fills it. Until card 098 a registered Predicate and input accept a `Ctx` beside the raw `TriggerContext`, so `Firing` can move to the `Ctx` by itself.

## prerequisites

- 091 (gives `Ctx` its constructor)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-2/FORM.md`, §4
- `src/substrate/topology/registration.py`
- `src/substrate/topology/definition.py`
- `src/substrate/trigger/definition.py`
- `src/substrate/trigger/context.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The same Triggers and Routes are registered, in the same order, with the same subscriptions, policies and cooldowns.
- A Trigger on several event types decodes to the first, as today.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/topology/registration.py`
- `src/substrate/topology/definition.py`

### Edits

**`src/substrate/topology/registration.py`**, lines 17–18. Old:

```python
from ..trigger import Cooldown, FiringPolicy
from ..trigger.context import TriggerContext
```

New:

```python
from ..trigger import Cooldown, Ctx, FiringPolicy
from ..trigger.context import TriggerContext
```

**`src/substrate/topology/registration.py`**, lines 43–51. Old:

```python
@dataclass(frozen=True)
class TriggerReg:
    id: str
    subscription: Subscription
    predicate: Callable[[TriggerContext], bool]
    starts: str
    input_builder: Callable[[TriggerContext], Any]
    policy: FiringPolicy
    cooldown: Cooldown
```

New:

```python
@dataclass(frozen=True)
class TriggerReg:
    id: str
    subscription: Subscription
    on: type
    predicate: Callable[[TriggerContext | Ctx[Any]], bool]
    starts: str
    input_builder: Callable[[TriggerContext | Ctx[Any]], Any]
    policy: FiringPolicy
    cooldown: Cooldown
```

**`src/substrate/topology/definition.py`**, lines 116–144, in `Topology.to_registration`. Old:

```python
        for t in self.triggers:
            kinds = frozenset(_wire_kind(k) for k in t._on_kinds)
            event_type = t.on if not isinstance(t.on, tuple) else t._on_kinds[0]
            subscription = _Subscription(kinds=kinds)
            if subscription.is_empty():
                raise RegistrationError(
                    f'trigger "{t.id}": subscription is empty; subscribe to a kind/producer.'
                )
            policy = t.policy or _PerEvent()
            cooldown = t.cooldown
            if cooldown is None and isinstance(policy, _WhileTrue):
                cooldown = policy.cooldown
            cooldown = cooldown or _Logical(0)
            if isinstance(cooldown, _WallClock):
                reg.has_wall_clock_cooldown = True
            reg.triggers.append(
                TriggerReg(
                    t.id,
                    subscription,
                    _lower(t.when, event_type),
                    t.start.kind,
                    _lower(t.input, event_type),
                    policy,
                    cooldown,
                )
            )
        for r in self.routes:
            kinds = frozenset(_wire_kind(k) for k in r._on_kinds)
            subscription = _Subscription(kinds=kinds)
```

New:

```python
        reg.triggers.extend(_trigger_reg(t) for t in self.triggers)
        reg.has_wall_clock_cooldown = any(isinstance(t.cooldown, _WallClock) for t in reg.triggers)
        for r in self.routes:
            subscription = _Subscription(kinds=_subscribed_kinds(r))
```

**`src/substrate/topology/definition.py`**, lines 169–171 before the edit above. Old:

```python
def _wire_kind(t: type) -> str:
    wk = getattr(t, "wire_kind", None)
    return wk if isinstance(wk, str) else t.__name__
```

New:

```python
def _wire_kind(t: type) -> str:
    wk = getattr(t, "wire_kind", None)
    return wk if isinstance(wk, str) else t.__name__


def _subscribed_kinds(part: _Trigger[Any, Any] | _Route[Any, Any]) -> frozenset[str]:
    return frozenset(_wire_kind(event_type) for event_type in part._on_kinds)


def _trigger_reg(trigger: _Trigger[Any, Any]) -> TriggerReg:
    subscription = _Subscription(kinds=_subscribed_kinds(trigger))
    if subscription.is_empty():
        raise RegistrationError(
            f'trigger "{trigger.id}": subscription is empty; subscribe to a kind/producer.'
        )
    event_type = trigger._on_kinds[0]
    policy = trigger.policy or _PerEvent()
    cooldown = trigger.cooldown
    if cooldown is None and isinstance(policy, _WhileTrue):
        cooldown = policy.cooldown
    return TriggerReg(
        id=trigger.id,
        subscription=subscription,
        on=event_type,
        predicate=_lower(trigger.when, event_type),
        starts=trigger.start.kind,
        input_builder=_lower(trigger.input, event_type),
        policy=policy,
        cooldown=cooldown or _Logical(0),
    )
```

**`src/substrate/topology/definition.py`**, lines 245–250 before the edits above. Old:

```python
def _lower(f: Any, on: type) -> Any:

    def call(raw: Any) -> Any:
        return f(_Ctx(raw, on))

    return call
```

New:

```python
def _lower(f: Any, on: type) -> Any:

    def call(raw: Any) -> Any:
        return f(raw if isinstance(raw, _Ctx) else _Ctx(raw, on))

    return call
```

### Content assertions

- `uv run --locked --extra dev --python 3.12 python -c "import dataclasses; from substrate.topology import TriggerReg; raise SystemExit('on' not in {f.name for f in dataclasses.fields(TriggerReg)})"`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/topology/registration.py src/substrate/topology/definition.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/topology/registration.py src/substrate/topology/definition.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/topology tests/route tests/cli/test_command_line.py tests/runtime/test_robustness_storage_and_cooldown.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 14: registering a Trigger is one function, `_trigger_reg`, and the empty subscription raises first.
- 16: whether a wall-clock cooldown is registered is worked out from the registered Triggers, `any(isinstance(t.cooldown, _WallClock) for t in reg.triggers)`.
- 12: `_subscribed_kinds` serves the Triggers and the Routes, which wrote the same line.

## done criteria

Every `TriggerReg` carries the type its context decodes to.

## notes

`t.on if not isinstance(t.on, tuple) else t._on_kinds[0]` and `t._on_kinds[0]` are the same value, since `_on_kinds` wraps a single type in a tuple. The old code read it before it checked the subscription, so `on=()` raised `IndexError`; it now reaches the `RegistrationError` that was written for it. No other input gives a different result.

`TriggerReg` is built in this one place; the test in `tests/cli/test_command_line.py` copies one with `dataclasses.replace`, which keeps `on`. `ANN401` is not checked on `definition.py` yet: cards 098 and 101 take its findings. Card 059 of `readers` changes line 36 of `registration.py`; this card leaves it alone. The names of `_wire_kind` stay for pass 3, which gives that rule one home.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
