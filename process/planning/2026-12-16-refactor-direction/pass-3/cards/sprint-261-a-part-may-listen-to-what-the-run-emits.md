---
id: 261
status: pending
phase: 3
pass_kind: functional
---

# Sprint 261 — a Trigger or a Route may listen to an event the run itself emits

## scope

The constructor of `Topology` accepts a Trigger or a Route on a lifecycle event, such as `ProducerFailed`, without `external`. It compares the kinds that events are recorded under, as the Bus does, and counts the twelve lifecycle kinds as emitted in every Topology. `tests/topology/test_validate.py` covers a Trigger, a Route, and an application event that only shares a lifecycle event's name.

## prerequisites

- 009 (adds `recorded_kind`)
- 132 (creates `tests/topology/test_validate.py`)
- 149 (adds `input_producer`, which the refusal names)
- 153 (writes `_refuse_unconnected`)
- 213 (its test reads the beginning of the refusal)
- 244 (the last card that changes `topology/topology.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-3/DECK-callers.md`, "Gaps", 1
- `process/planning/2026-12-16-refactor-direction/PLAN-2026-12-16-refactor-direction-r4.md`, pass 3, the row of the input Producer, and pass 6
- `src/substrate/topology/topology.py`
- `src/substrate/event/kinds.py`
- `src/substrate/trigger/trigger.py`, `event_types`
- `src/substrate/route/route.py`, `event_types`
- `tests/topology/test_validate.py`

## signal contract

### Emits

- none — no kind and no field is added

### Consumes

- the files under `context_files`

### Invariants

- Every Topology that could be declared before can be declared now, and `external` keeps working.
- A Trigger or a Route on an application event that no Producer emits and `external` does not name is refused by the constructor with a `ValueError` that begins as before: `trigger <id>: no producer emits <name>`, `route <id>: no producer emits <name>`.
- The run records do not change.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/topology/topology.py`
- `tests/topology/test_validate.py`

### Edits

**`src/substrate/topology/topology.py`**, the import of the kinds, as card 244 leaves it. Old:

```python
from ..event.kinds import RESERVED_PREFIX, is_reserved as _is_reserved
```

New:

```python
from ..event.kinds import (
    LIFECYCLE_KINDS,
    RESERVED_PREFIX,
    is_reserved as _is_reserved,
    recorded_kind,
)
```

**`src/substrate/topology/topology.py`**, `_refuse_unconnected`, as cards 068 and 153 leave it. Old:

```python
    def _refuse_unconnected(self) -> None:
        emitted = {e.__name__ for p in self.producers for e in p.emits}
        emitted |= {x.__name__ for x in self.external}
        for t in self.triggers:
            if t.start not in self.producers:
                raise ValueError(f"trigger {t.id}: starts undeclared producer {t.start.kind}")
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

New:

```python
    def _refuse_unconnected(self) -> None:
        emitted = self._emitted_kinds()
        for trigger in self.triggers:
            if trigger.start not in self.producers:
                raise ValueError(
                    f"trigger {trigger.id}: starts undeclared producer {trigger.start.kind}"
                )
            _refuse_unless_emitted(f"trigger {trigger.id}", trigger.event_types, emitted)
        for route in self.routes:
            _refuse_unless_emitted(f"route {route.id}", route.event_types, emitted)

    def _emitted_kinds(self) -> frozenset[str]:
        declared = [event_type for producer in self.producers for event_type in producer.emits]
        return frozenset(LIFECYCLE_KINDS).union(
            recorded_kind(event_type) for event_type in (*declared, *self.external)
        )
```

**`src/substrate/topology/topology.py`**, the head of `_refuse_unless_event_schema`. Old:

```python
def _refuse_unless_event_schema(kind: str, schema: type[Any]) -> None:
```

New:

```python
def _refuse_unless_emitted(
    listener: str, event_types: tuple[type[Any], ...], emitted: frozenset[str]
) -> None:
    for event_type in event_types:
        if recorded_kind(event_type) not in emitted:
            raise ValueError(
                f"{listener}: no producer emits {event_type.__name__} "
                f"(declare an input_producer for it if it arrives from outside)"
            )


def _refuse_unless_event_schema(kind: str, schema: type[Any]) -> None:
```

**`tests/topology/test_validate.py`**, line 3, as card 132 writes it. Old:

```python
"""Tests what `Topology.validate` refuses before a run, and the bodies a run is given."""
```

New:

```python
"""Tests what a Topology accepts and refuses before a run, and the bodies a run is given."""
```

**`tests/topology/test_validate.py`**, the imports. Old:

```python
from msgspec import Struct

from substrate.event import Subscription
from substrate.exceptions import RegistrationError
```

New:

```python
from msgspec import Struct, defstruct

from substrate.event import Subscription
from substrate.event.lifecycle import ProducerFailed
from substrate.exceptions import RegistrationError
```

**`tests/topology/test_validate.py`**, before the test of the bodies. Old:

```python
def test_each_run_gets_its_own_body_of_a_producer_with_state() -> None:
```

New:

```python
@pytest.mark.parametrize(
    "listeners",
    [
        {"triggers": (Trigger(ProducerFailed, _WRITER, lambda context: None),)},
        {"routes": (Route(ProducerFailed, Slot(str), lambda failed: failed.error),)},
    ],
)
def test_a_part_may_listen_to_an_event_the_run_emits(listeners: Any) -> None:
    _topology(**listeners).validate()


def test_an_event_that_only_shares_the_name_of_a_lifecycle_event_is_refused() -> None:
    namesake = defstruct("ProducerFailed", [("error", str)], frozen=True)

    with pytest.raises(ValueError, match="no producer emits ProducerFailed"):
        _topology(triggers=(Trigger(namesake, _WRITER, lambda context: None),))


def test_each_run_gets_its_own_body_of_a_producer_with_state() -> None:
```

### Content assertions

- `sh -c 'test "$(grep -c "no producer emits" src/substrate/topology/topology.py)" -eq 1'`
- `sh -c '! grep -n "Topology(external=" src/substrate/topology/topology.py'`
- `grep -q "frozenset(LIFECYCLE_KINDS)" src/substrate/topology/topology.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/topology/topology.py tests/topology/test_validate.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/topology/topology.py tests/topology/test_validate.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/topology tests/runtime tests/cli tests/test_structure.py` returns 0

## observation contract

### Expected log substrings

- `substrate validate` on a module whose Trigger is on an event no part emits still writes `no producer emits FailEvent` and returns 64 (`tests/cli/test_command_line.py`).

### Expected runtime signals

- none from this card; card 262 runs a Topology whose Trigger fires on `substrate.ProducerFailed` without `external`.

## rules

- 12: the card uses `LIFECYCLE_KINDS` and `recorded_kind`, which exist. The check for Triggers and the check for Routes were written twice, and they change for one reason, so they are one function.
- 14: `_refuse_unconnected` names its steps; `_emitted_kinds` answers and `_refuse_unless_emitted` refuses.
- 16: which kinds the run emits is read from `event/kinds.py`.
- 17: the parts are named by their words, not by one letter.
- 21: the tests declare a Topology as its author does.

## done criteria

A Trigger on `ProducerFailed` is declared with no word of `external`.

## notes

This closes gap 1 of `DECK-callers.md`. The plan replaces `external` by an input Producer, and an input Producer cannot emit a reserved kind. Without this card pass 6 could not remove `external`, because every Trigger on a lifecycle event needed it.

The old check compared class names. `recorded_kind(ProducerFailed)` is `substrate.ProducerFailed`, so an application's own `ProducerFailed`, recorded as `ProducerFailed`, is still refused unless a Producer emits it. The Bus sends events to parts by the same kinds (`Trigger.kinds`, `Route.kinds`).

The words in brackets in the refusal named `external`, which is deprecated; they now name the form that replaces it, and a Route's refusal has them too. No test in either repository reads them.

`DECK-run.md` lists the check written twice among the breaks no card mends. This card rewrites the function, so it mends it.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept.
