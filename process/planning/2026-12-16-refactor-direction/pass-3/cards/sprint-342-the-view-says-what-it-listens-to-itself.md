---
id: 342
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 342 — the View alone says what it listens to

## scope

`ViewShape`, the property `View.subscription` and the read of a projection's `subscription` go from `view/view.py`.

## prerequisites

- 331 (added the read that goes)
- 332 to 337 (substrate's projections and tests)
- 338 to 340 (substrate-ui's)
- 341 (the faces)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/view/view.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `View` keeps its fields, `kinds`, `producers`, `for_new_run`, `update` and `value`.
- The old form, `View(name, make, decode)`, still works.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/view/view.py`

### Edits

**`src/substrate/view/view.py`**, lines 9–11. Old:

```python
from typing import Any, NewType, Protocol, Self, runtime_checkable

from ..event import Event, Subscription
```

New:

```python
from typing import Any, NewType, Self

from ..event import Event
```

**`src/substrate/view/view.py`**, lines 17–33. Old:

```python
type Source = type[Any] | Producer[Any, Any]


@runtime_checkable
class ViewShape(Protocol):
    @property
    def subscription(self) -> Subscription: ...

    @property
    def deterministic(self) -> bool: ...

    def update(self, event: Event) -> None: ...
    def value(self) -> object: ...


@dataclass(eq=False)
class View[T]:
```

New:

```python
type Source = type[Any] | Producer[Any, Any]


@dataclass(eq=False)
class View[T]:
```

**`src/substrate/view/view.py`**, lines 56–75, as card 331 leaves them. Old:

```python
    @property
    def kinds(self) -> frozenset[str]:
        if self.fold is None:
            projected: frozenset[str] = getattr(self._state, "subscription", self._state).kinds
            return projected
        return recorded_kinds(source for source in self.sources if isinstance(source, type))

    @property
    def producers(self) -> frozenset[str]:
        if self.fold is None:
            projected: frozenset[str] = getattr(self._state, "subscription", self._state).producers
            return projected
        return frozenset(source.kind for source in self.sources if isinstance(source, Producer))

    @property
    def subscription(self) -> Subscription:
        return Subscription(kinds=self.kinds, producers=self.producers)

    def for_new_run(self) -> Self:
        return replace(self)
```

New:

```python
    @property
    def kinds(self) -> frozenset[str]:
        if self.fold is None:
            projected: frozenset[str] = self._state.kinds
            return projected
        return recorded_kinds(source for source in self.sources if isinstance(source, type))

    @property
    def producers(self) -> frozenset[str]:
        if self.fold is None:
            projected: frozenset[str] = self._state.producers
            return projected
        return frozenset(source.kind for source in self.sources if isinstance(source, Producer))

    def for_new_run(self) -> Self:
        return replace(self)
```

### Content assertions

- `sh -c '! grep -niE "subscription|ViewShape|Protocol" src/substrate/view/view.py'`
- `sh -c '! git grep -nw ViewShape -- "*.py"'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/view/view.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/view/view.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/view tests/bus tests/record tests/trigger tests/topology tests/runtime tests/producer tests/examples tests/conformance tests/test_structure.py` returns 0

## observation contract

None beyond the tests.

## rules

- 11: code nobody uses is deleted.
- 16: what a View listens to is in its `on`, or in the projection the old form makes, and nowhere else.

## done criteria

The View has two answers to what it listens to, `kinds` and `producers`, and no third that repeats them.

## notes

From here a projection that holds only a `Subscription` fails with an `AttributeError` on `kinds`. None is left in either repository.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
