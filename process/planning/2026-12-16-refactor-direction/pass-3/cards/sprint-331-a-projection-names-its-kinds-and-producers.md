---
id: 331
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 331 — a projection names its own kinds and producers

## scope

A `View` in the old form reads what it listens to from the `kinds` and `producers` of the projection it makes. A projection that still holds a `Subscription` is read through it, until card 342. `tests/view/test_view.py` tests the old form with a projection that names the two itself.

## prerequisites

- none; cards 001–267 are built

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/view/view.py`
- `tests/view/test_view.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- A projection with a `subscription` gives its View the same `kinds` and `producers` as before.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/view/view.py`
- `tests/view/test_view.py`

### Edits

**`src/substrate/view/view.py`**, lines 56–68. Old:

```python
    @property
    def kinds(self) -> frozenset[str]:
        if self.fold is None:
            projected: frozenset[str] = self._state.subscription.kinds
            return projected
        return recorded_kinds(source for source in self.sources if isinstance(source, type))

    @property
    def producers(self) -> frozenset[str]:
        if self.fold is None:
            projected: frozenset[str] = self._state.subscription.producers
            return projected
        return frozenset(source.kind for source in self.sources if isinstance(source, Producer))
```

New:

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
```

**`tests/view/test_view.py`**, line 8. Old:

```python
from substrate.event import Event, Subscription
```

New:

```python
from substrate.event import Event
```

**`tests/view/test_view.py`**, lines 43–48. Old:

```python
class _ReadingCount:
    deterministic = True

    def __init__(self):
        self.subscription = Subscription(kinds=frozenset({"Reading"}))
        self._count = 0
```

New:

```python
class _ReadingCount:
    kinds = frozenset({"Reading"})
    producers = frozenset({"sensor"})

    def __init__(self):
        self._count = 0
```

**`tests/view/test_view.py`**, lines 87–89. Old:

```python
    assert view.kinds == {"Reading", "substrate.ProducerStarted"}
    assert view.producers == {"sensor"}
    assert view.subscription == Subscription(kinds=view.kinds, producers=view.producers)
```

New:

```python
    assert view.kinds == {"Reading", "substrate.ProducerStarted"}
    assert view.producers == {"sensor"}
```

**`tests/view/test_view.py`**, lines 102–110. Old:

```python
def test_the_old_form_folds_through_the_projection_it_makes():
    view = View(ViewName("readings"), _ReadingCount, str)

    view.update(_reading(18))
    view.update(_reading(24))

    assert view.subscription == Subscription(kinds=frozenset({"Reading"}))
    assert view.value() == "2"
    assert view.for_new_run().value() == "0"
```

New:

```python
def test_the_old_form_listens_to_what_its_projection_names():
    view = View(ViewName("readings"), _ReadingCount, str)

    assert view.kinds == {"Reading"}
    assert view.producers == {"sensor"}


def test_the_old_form_folds_through_the_projection_it_makes():
    view = View(ViewName("readings"), _ReadingCount, str)

    view.update(_reading(18))
    view.update(_reading(24))

    assert view.value() == "2"
    assert view.for_new_run().value() == "0"
```

### Content assertions

- `sh -c 'test "$(grep -c "getattr(self._state, \"subscription\", self._state)" src/substrate/view/view.py)" = 2'`
- `sh -c '! grep -niw subscription tests/view/test_view.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/view/view.py tests/view/test_view.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/view/view.py tests/view/test_view.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/view tests/topology tests/runtime tests/record` returns 0

## observation contract

None beyond the tests.

## rules

- 12: a `Subscription` already has the two names, `kinds` and `producers`, so one read serves the old projection and the new.
- 16: what a projection listens to is stated once, on the projection.
- 21: each of the two tests checks one behavior through the View.

## done criteria

An old-form View works with a projection that has never heard of `Subscription`, and every projection that has one still works.

## notes

This is the first step of a parallel change. The projections move in cards 332 and 335 to 340, in both repositories, and card 342 takes the `getattr` out again. substrate-ui therefore works after every card between.

The two checks on `view.subscription` go because the property goes in card 342; the checks on `kinds` and `producers` hold the same facts. No test is removed.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
