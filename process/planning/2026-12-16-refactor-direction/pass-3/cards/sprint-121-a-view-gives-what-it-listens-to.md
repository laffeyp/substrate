---
id: 121
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 121 — a View gives the kinds and the Producers it listens to

## scope

`View` gains two public properties, `kinds` and `producers`, as a Trigger and a Route have `kinds`. Its `subscription` is worked out from the two, so the Bus can dispatch without a `Subscription`.

## prerequisites

- 064 (creates `view/view.py` and `tests/view/test_view.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/PLAN-2026-12-16-refactor-direction-r4.md`, pass 3, the row of `Subscription`
- `src/substrate/view/view.py`
- `src/substrate/event/event.py`
- `tests/view/test_view.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `view.subscription` gives the same `Subscription` as before, in the new form and the old.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/view/view.py`
- `tests/view/test_view.py`

### Edits

**`src/substrate/view/view.py`**, in `View`, as card 064 leaves the file. Old:

```python
    @property
    def subscription(self) -> Subscription:
        if self.fold is None:
            projected: Subscription = self._state.subscription
            return projected
        sources = self.on if isinstance(self.on, tuple) else (self.on,)
        return Subscription(
            kinds=frozenset(
                recorded_kind(source) for source in sources if isinstance(source, type)
            ),
            producers=frozenset(source.kind for source in sources if isinstance(source, Producer)),
        )
```

New:

```python
    @property
    def sources(self) -> tuple[Source, ...]:
        return self.on if isinstance(self.on, tuple) else (self.on,)

    @property
    def kinds(self) -> frozenset[str]:
        if self.fold is None:
            projected: frozenset[str] = self._state.subscription.kinds
            return projected
        return frozenset(
            recorded_kind(source) for source in self.sources if isinstance(source, type)
        )

    @property
    def producers(self) -> frozenset[str]:
        if self.fold is None:
            projected: frozenset[str] = self._state.subscription.producers
            return projected
        return frozenset(source.kind for source in self.sources if isinstance(source, Producer))

    @property
    def subscription(self) -> Subscription:
        return Subscription(kinds=self.kinds, producers=self.producers)
```

**`tests/view/test_view.py`**, the test `test_a_view_listens_to_event_types_and_producers`, as card 064 writes it. Old:

```python
    view = _warmest(on=(Reading, ProducerStarted, Producer(sensor, (Reading,))))

    assert view.subscription == Subscription(
        kinds=frozenset({"Reading", "substrate.ProducerStarted"}),
        producers=frozenset({"sensor"}),
    )
```

New:

```python
    view = _warmest(on=(Reading, ProducerStarted, Producer(sensor, (Reading,))))

    assert view.kinds == {"Reading", "substrate.ProducerStarted"}
    assert view.producers == {"sensor"}
    assert view.subscription == Subscription(kinds=view.kinds, producers=view.producers)
```

### Content assertions

- `sh -c 'test "$(grep -cE "def (kinds|producers)\(self\) -> frozenset" src/substrate/view/view.py)" -eq 2'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/view/view.py tests/view/test_view.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/view/view.py tests/view/test_view.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/view tests/topology tests/record/test_inspect.py tests/test_structure.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 11: what a View listens to is its own `on`, and it says so itself.
- 12: the properties use `recorded_kind` and `Producer.kind`.
- 17: `kinds` is the word `Trigger` and `Route` already use.

## done criteria

A View answers `kinds` and `producers`, and `subscription` is worked out from them.

## notes

`subscription` stays for `view_at` in `record/projections/provenance.py` and `to_registration()`. The file belongs to the group `parts`; this card follows its last change to it.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
