---
id: 444
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 444 — the session passes no `external`

*Committed in substrate-ui.*

## scope

`SESSION_EXTERNAL` goes, and the session topology passes no `external`. Every event a Trigger of the session listens to is a lifecycle event or is declared by a Producer.

## prerequisites

- 393, 412, 419 (change `events.py` and `test_kind_names.py`)
- 443 (declares the events that `SESSION_EXTERNAL` stood for)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `topologies/session/events.py`, as card 393 leaves it
- `topologies/session/topology_definition.py`, as card 442 leaves it
- `../substrate/src/substrate/topology/topology.py`, `_refuse_unconnected`
- the three tests below

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No record changes: the manifest of a run does not hold `external`.

## artifact contract

### Files created

- none

### Files modified

- `topologies/session/events.py`
- `topologies/session/topology_definition.py`
- `tests/orchestration/session/test_kind_names.py`, `test_session_declared.py`, `test_session_topology_order.py`, the assertions on the tuple
- `WORKING_AGREEMENT.md`, a row and a line

### Edits

1. **`topologies/session/events.py`**. The import goes:

```python
from substrate import ProducerCancelled, ProducerCompleted, ProducerFailed, RunStarted
```

Its last lines go:

```python


SESSION_EXTERNAL: tuple[type[Any], ...] = (
    RunStarted,
    ProducerCompleted,
    ProducerFailed,
    ProducerCancelled,
    SessionEndRequested,
    InterruptRequested,
    ToolProgress,
)
```

2. **`topologies/session/topology_definition.py`**. The import goes:

```python
from topologies.session.events import SESSION_EXTERNAL
```

In the call to `Topology`, the line goes:

```python
        external=SESSION_EXTERNAL,
```

3. **`tests/orchestration/session/test_kind_names.py`**, as cards 393 and 412 leave it. Old:

```python
def test_the_topology_writes_only_declared_kinds_and_declares_what_it_injects() -> None:
```

New:

```python
def test_the_topology_writes_only_declared_kinds() -> None:
```

The line goes:

```python
        assert ToolProgress in session.external
```

**`tests/orchestration/session/test_session_declared.py`**, at the end of `test_session_is_a_topology_built_from_typed_parts`, these lines go:

```python
    assert {e.__name__ for e in topo.external} == {
        "RunStarted",
        "ProducerCompleted",
        "ProducerFailed",
        "ProducerCancelled",
        "SessionEndRequested",
        "InterruptRequested",
        "ToolProgress",
    }
```

**`tests/orchestration/session/test_session_topology_order.py`**. In its docstring. Old:

```python
"""The Producer kinds, Triggers, Views, initial Producer and external kinds of a built session
are the lists the split of `session_topology` must keep, in order (check 3.8)."""
```

New:

```python
"""The Producers, Triggers, Views and initial Producers a session registers, in their order."""
```

The import goes:

```python
from substrate.event import recorded_kind
```

In `_shape`, the line goes:

```python
        "external": sorted(recorded_kind(event_type) for event_type in topology.external),
```

In `EXPECTED`, this block goes three times, from `"plain"`, `"full"` and `"run"`:

```python
        "external": [
            "InterruptRequested",
            "SessionEndRequested",
            "ToolProgress",
            "substrate.ProducerCancelled",
            "substrate.ProducerCompleted",
            "substrate.ProducerFailed",
            "substrate.RunStarted",
        ],
```

and this one once, from `"ci"`:

```python
        "external": [
            "InterruptRequested",
            "Park",
            "SessionEndRequested",
            "ToolProgress",
            "substrate.ProducerCancelled",
            "substrate.ProducerCompleted",
            "substrate.ProducerFailed",
            "substrate.RunStarted",
        ],
```

4. **`WORKING_AGREEMENT.md`**, the row of the runtime factory. Old:

```
| Session external events and runtime factory: `SESSION_EXTERNAL`, `create_runtime` |
```

New:

```
| The Runtime of a turn: `create_runtime` |
```

In "Refactor follow-up canonical homes", inside its paragraph. Old:

```
External event admission: topologies/session/events.py.
```

New:

```
Events from outside a run: topologies/session/session_inputs/input_producer.py.
```

### Content assertions

- `sh -c '! git grep -nE "SESSION_EXTERNAL" -- "*.py" WORKING_AGREEMENT.md ":(exclude)_deprecated" ":(exclude)runs" ":(exclude)process"'`
- `sh -c '! grep -nE "external" topologies/session/topology_definition.py topologies/session/events.py'`
- `git diff --exit-code -- tests/orchestration/fixtures web/vocabulary`

### Command exit codes

- `uv run --project . ruff check topologies tests/orchestration/session` returns 0
- `uv run --project . ruff format --check topologies tests/orchestration/session` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check topologies/session/events.py topologies/session/topology_definition.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/gen_kinds.py --check` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python scripts/check_server_refs.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/session tests/orchestration/applications/test_golden_master.py tests/orchestration/test_modules_import_alone.py -k "not real_model" -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. `Topology` refuses at once a Trigger whose event nothing emits, so a missing declaration would stop every test that builds a session.

## rules

- 11: what nobody uses is deleted.
- 16: the events from outside have one list, that of `SESSION_INPUT`.

## done criteria

The session uses no deprecated form of substrate to name an event.

## notes

Assertions go from three tests, under C12: each reads `Topology.external`, the form this card moves the session off. What they guarded, that each event has an emitter, `Topology` checks itself. The kinds each Trigger listens to are still pinned in `test_session_topology_order.py`.

The lifecycle events need no declaration: `_emitted_kinds` of `Topology` counts every one.

The two CI sessions still pass `external=base.external + (Park,)`, which is `(Park,)` now. Card 446 takes it out.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two modules and the tests that name what goes, one concept.
