---
id: 152
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 152 — a namespaced Trigger reads its namespace and carries it once in its id

## scope

`Firing` gives the Trigger's namespace to the context it makes. `Trigger.id` puts a namespace before its name once, when the Trigger and the Producer it starts have the same one.

## prerequisites

- 123, 125 (change `trigger/trigger.py` and create `trigger/firing.py`)
- 151 (gives `Ctx` its namespace)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/trigger/trigger.py`
- `src/substrate/trigger/firing.py`
- `src/substrate/trigger/context.py`
- `src/substrate/producer/producer.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The id of a Trigger without a namespace, or whose Producer has another, does not change.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/trigger/trigger.py`
- `src/substrate/trigger/firing.py`

### Edits

**`src/substrate/trigger/trigger.py`**, the import of `dataclass`, as card 073 writes it. Old:

```python
from dataclasses import dataclass
```

New:

```python
from dataclasses import dataclass, replace
```

**`src/substrate/trigger/trigger.py`**, in `Trigger.id`, as card 073 writes it. Old:

```python
            qualifier = "" if when.name is None else f"-{kebab(when.name)}"
            base = f"{self.start.kind}{qualifier}-on-{event}"
```

New:

```python
            qualifier = "" if when.name is None else f"-{kebab(when.name)}"
            shares_namespace = self.start.namespace == self.namespace
            start = replace(self.start, namespace=None) if shares_namespace else self.start
            base = f"{start.kind}{qualifier}-on-{event}"
```

**`src/substrate/trigger/firing.py`**, in `answer`, as card 125 writes it. Old:

```python
        context: Ctx[Any] = Ctx(event, self._trigger.event_types[0], views, staged)
```

New:

```python
        trigger = self._trigger
        context: Ctx[Any] = Ctx(event, trigger.event_types[0], views, staged, trigger.namespace)
```

**`src/substrate/trigger/firing.py`**, the next use of the Trigger in `answer`. Old:

```python
            holds = self._trigger.when(context)
```

New:

```python
            holds = trigger.when(context)
```

### Content assertions

- `uv run --locked --extra dev --python 3.12 python -c "from dataclasses import replace; from substrate import Producer, Trigger; judge = lambda given: None; judge.__name__ = 'judge'; plain = Producer(judge, ()); named = replace(plain, namespace='left'); ids = [Trigger(int, start, None, namespace=ns).id for start, ns in ((plain, None), (plain, 'left'), (named, 'left'), (named, None))]; raise SystemExit(ids != ['judge-on-int', 'left-judge-on-int', 'left-judge-on-int', 'left-judge-on-int'])"`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/trigger/trigger.py src/substrate/trigger/firing.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/trigger/trigger.py src/substrate/trigger/firing.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/trigger tests/topology tests/bus tests/runtime/test_runtime.py tests/test_structure.py` returns 0

## observation contract

None beyond the tests; `tests/topology/test_composition.py` of card 154 runs namespaced Triggers.

## rules

- 11: the Trigger's id is the Trigger's knowledge.
- 12: `dataclasses.replace` gives the Producer without its namespace.

## done criteria

A namespaced Trigger that starts a Producer of the same namespace has that namespace once in its id.

## notes

`Fragment.namespaced` leaves `trigger.start` as it was, so its ids hold the namespace once already. `Topology.namespaced`, in card 154, renames the Producer a Trigger starts as well, which a Topology must do for the Trigger to start a Producer it declares.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
