---
id: 336
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 336 — the refusal of a part that listens to nothing speaks of `on`

## scope

`Topology.validate()` refuses a View, a Trigger or a Route that listens to nothing with a message that says so and names `on`. Today the three messages say "subscription is empty". The test of the View's refusal uses a projection without a `Subscription`.

## prerequisites

- 331 (a View reads `kinds` and `producers` from the projection it makes)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/topology/topology.py`
- `tests/runtime/test_robustness_failures.py`
- `tests/topology/test_validate.py`

## signal contract

### Emits

- none — no run starts

### Consumes

- the files under `context_files`

### Invariants

- The same Topologies are refused, with a `RegistrationError` that names the part.
- `TriggerManifest.subscription`, a field of the run record, keeps its name.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/topology/topology.py`
- `tests/runtime/test_robustness_failures.py`

### Edits

**`src/substrate/topology/topology.py`**, lines 154–167. Old:

```python
        for view in self.views:
            if not view.kinds and not view.producers:
                raise RegistrationError(
                    f'view "{view.wire_name}": subscription is empty; subscribe to a kind/producer '
                    f"(both empty is never an implicit subscribe-to-everything)."
                )
        for trigger in self.triggers:
            if not trigger.kinds:
                raise RegistrationError(
                    f'trigger "{trigger.id}": subscription is empty; subscribe to a kind/producer.'
                )
        for route in self.routes:
            if not route.kinds:
                raise RegistrationError(f'route "{route.id}": subscription is empty.')
```

New:

```python
        for view in self.views:
            if not view.kinds and not view.producers:
                raise RegistrationError(
                    f'view "{view.wire_name}" listens to nothing; '
                    f"give its `on` an event type or a Producer."
                )
        for trigger in self.triggers:
            if not trigger.kinds:
                raise RegistrationError(
                    f'trigger "{trigger.id}" listens to nothing; give its `on` an event type.'
                )
        for route in self.routes:
            if not route.kinds:
                raise RegistrationError(
                    f'route "{route.id}" listens to nothing; give its `on` an event type.'
                )
```

**`tests/runtime/test_robustness_failures.py`**, line 7, removed. Old:

```python
from substrate.event import Subscription
```

**`tests/runtime/test_robustness_failures.py`**, lines 47–64. Old:

```python
def test_empty_view_subscription_rejected():
    class Empty:
        deterministic = True
        subscription = Subscription()

        def update(self, event):
            pass

        def value(self):
            return None

    topology = Topology(
        producers=(count_three_producer,),
        views=(View(ViewName("empty"), Empty, lambda raw: raw),),
        initial=(Initial(count_three_producer, None),),
    )
    with pytest.raises(RegistrationError, match="subscription is empty"):
        topology.validate()
```

New:

```python
def test_a_view_that_listens_to_nothing_is_refused():
    class Empty:
        kinds = frozenset()
        producers = frozenset()

        def update(self, event):
            pass

        def value(self):
            return None

    topology = Topology(
        producers=(count_three_producer,),
        views=(View(ViewName("empty"), Empty, lambda raw: raw),),
        initial=(Initial(count_three_producer, None),),
    )

    with pytest.raises(RegistrationError, match='view "empty" listens to nothing'):
        topology.validate()
```

### Content assertions

- `sh -c '! grep -nE "subscription is empty|subscribe to" src/substrate/topology/topology.py'`
- `sh -c 'test "$(grep -c "listens to nothing" src/substrate/topology/topology.py)" = 3'`
- `sh -c '! grep -niw subscription tests/runtime/test_robustness_failures.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/topology/topology.py tests/runtime/test_robustness_failures.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/topology/topology.py tests/runtime/test_robustness_failures.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/runtime/test_robustness_failures.py tests/topology tests/cli tests/test_structure.py` returns 0

## observation contract

None beyond the tests.

## rules

- 17: one word for one thing. `docs/api.md` says "`on` says what the View listens to", and the refusal now uses the same words.
- 21: the test is named for the behavior.

## done criteria

An author whose part listens to nothing is told which part and which argument to give.

## notes

The old message told the author of a Trigger to subscribe to "a kind/producer", and a Trigger cannot listen to a Producer.

`tests/topology/test_validate.py` matches the three refusals by `view "deaf"`, `trigger` and `route`, which the new messages hold. No test in either repository but the one changed here reads the old words. The test keeps its case under a new name.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
