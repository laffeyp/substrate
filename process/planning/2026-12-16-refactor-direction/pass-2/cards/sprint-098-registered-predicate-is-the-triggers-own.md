---
id: 098
status: pending
phase: 2
pass_kind: architecture
---

# Sprint 098 — a registered Trigger holds its own when and input

## scope

`TriggerReg.predicate` is the Trigger's `when` and `TriggerReg.input_builder` its `input`, both taking a `Ctx`. `_lower` goes from `topology/definition.py`.

## prerequisites

- 096 (adds `_trigger_reg`)
- 097 (makes `Firing` pass a `Ctx`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-2/FORM.md`, §4
- `src/substrate/topology/registration.py`
- `src/substrate/topology/definition.py`
- `src/substrate/trigger/definition.py`

## signal contract

### Emits

- none — behavior-preserving; the frames are those of today

### Consumes

- the files under `context_files`

### Invariants

- A Predicate and an input are called with the same `Ctx` as before.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/topology/registration.py`
- `src/substrate/topology/definition.py`

### Edits

**`src/substrate/topology/registration.py`**, the imports as card 096 leaves them. Old:

```python
from ..trigger import Cooldown, Ctx, FiringPolicy
from ..trigger.context import TriggerContext
```

New:

```python
from ..trigger import Cooldown, Ctx, FiringPolicy
```

**`src/substrate/topology/registration.py`**, in `TriggerReg` as card 096 leaves it. Old:

```python
    predicate: Callable[[TriggerContext | Ctx[Any]], bool]
    starts: str
    input_builder: Callable[[TriggerContext | Ctx[Any]], Any]
```

New:

```python
    predicate: Callable[[Ctx[Any]], bool]
    starts: str
    input_builder: Callable[[Ctx[Any]], Any]
```

**`src/substrate/topology/definition.py`**, line 26. Old:

```python
from ..trigger.context import Ctx as _Ctx
from ..utils import describe_error as _describe_error
```

New:

```python
from ..utils import describe_error as _describe_error
```

**`src/substrate/topology/definition.py`**, the end of `_trigger_reg` as card 096 leaves it. Old:

```python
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
```

New:

```python
    policy = trigger.policy or _PerEvent()
    cooldown = trigger.cooldown
    if cooldown is None and isinstance(policy, _WhileTrue):
        cooldown = policy.cooldown
    return TriggerReg(
        id=trigger.id,
        subscription=subscription,
        on=trigger._on_kinds[0],
        predicate=trigger.when,
        starts=trigger.start.kind,
        input_builder=trigger.input,
```

**`src/substrate/topology/definition.py`**, near the end of the file, as card 096 leaves it. Old:

```python
def _lower(f: Any, on: type) -> Any:

    def call(raw: Any) -> Any:
        return f(raw if isinstance(raw, _Ctx) else _Ctx(raw, on))

    return call


def _lower_transform[E, S](f: Any, on: type[E], _slot_of: type[S]) -> Any:
```

New:

```python
def _lower_transform[E, S](f: Any, on: type[E], _slot_of: type[S]) -> Any:
```

### Content assertions

- `sh -c '! grep -n "TriggerContext\|_lower(\|_Ctx" src/substrate/topology/registration.py src/substrate/topology/definition.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/topology/registration.py src/substrate/topology/definition.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --select ANN401 src/substrate/topology/registration.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/topology/registration.py src/substrate/topology/definition.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/topology tests/route tests/runtime tests/conformance/test_conformance.py` returns 0
- `uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 11: the wrapper around each callback is gone, since `Firing` now builds what the callback takes: `predicate=trigger.when`.
- 16: the two fields say what the callbacks receive, `Callable[[Ctx[Any]], bool]`.

## done criteria

No code in `topology/` names `TriggerContext`, and the registration holds the Trigger's own functions.

## notes

`trigger.when` and `trigger.input` are instance attributes set by the dataclass, so reading them binds no `self`; the default `when`, `always`, is stored on the instance by `__init__` as any other value is. `docs/api.md:41` says a test can fire one Trigger's predicate and input directly from a registration. It still can, with `Ctx(event, trigger.on, views, staged)`.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
