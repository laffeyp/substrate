---
id: 042
status: pending
phase: 4
pass_kind: functional
---

# Sprint 042 — an event line reads an Event

## scope

`cli/utils.py` gains `producer_label` and `format_event_line`, which take a `ProducerRef` and an `Event` and print what `_producer_label` and `_format_event_line` print from a dict. The two old functions stay until card 054. `tests/cli/test_utils.py` covers the line.

## prerequisites

- 041 (changes both files)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/cli/utils.py`
- `src/substrate/event/event.py`
- `tests/cli/test_utils.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The line of an event is, character for character, the one the old function gives for its frame.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/cli/utils.py`
- `tests/cli/test_utils.py`

### Edits

**`src/substrate/cli/utils.py`**, the first import of `substrate`. Old:

```python
from substrate.event.kinds import (
    INPUT_BUILD_FAILED,
```

New:

```python
from substrate.event import Event, ProducerRef
from substrate.event.kinds import (
    INPUT_BUILD_FAILED,
```

**`src/substrate/cli/utils.py`**, after `FAILURE_KINDS`. Old:

```python
FAILURE_KINDS: frozenset[str] = frozenset(
    {PRODUCER_FAILED, INPUT_BUILD_FAILED, PREDICATE_QUARANTINED, PRODUCER_EMITTED_INVALID}
)
```

New:

```python
FAILURE_KINDS: frozenset[str] = frozenset(
    {PRODUCER_FAILED, INPUT_BUILD_FAILED, PREDICATE_QUARANTINED, PRODUCER_EMITTED_INVALID}
)

_ELIDED_FIELDS = frozenset({"topology", "schemas", "baseline"})


def producer_label(producer: ProducerRef) -> str:
    return f"{producer.kind}[{producer.instance}]"


def format_event_line(event: Event) -> str:
    fields = [] if event.producer is None else [f"producer={producer_label(event.producer)}"]
    if isinstance(event.payload, dict):
        fields.extend(
            f"{name}={value}" for name, value in event.payload.items() if name not in _ELIDED_FIELDS
        )
    return f"seq={event.seq:<5} {event.kind:<34} {'  '.join(fields)}"
```

**`tests/cli/test_utils.py`**, the imports, as card 041 leaves them. Old:

```python
from substrate.cli.utils import load_attribute, load_topology
```

New:

```python
from substrate.cli.utils import format_event_line, load_attribute, load_topology
from substrate.event import Event, ProducerRef
```

**`tests/cli/test_utils.py`**, the end of the file. Old:

```python
def test_a_topology_that_is_not_named_is_refused() -> None:
    with pytest.raises(click.ClickException, match="--topology-module is required"):
        load_topology(None)
```

New:

```python
def test_a_topology_that_is_not_named_is_refused() -> None:
    with pytest.raises(click.ClickException, match="--topology-module is required"):
        load_topology(None)


def test_an_event_line_gives_its_seq_its_kind_its_producer_and_its_fields() -> None:
    event = Event(
        seq=4,
        kind="Note",
        schema="Note@1",
        producer=ProducerRef(kind="write", instance="01J"),
        t=0.5,
        payload={"text": "tides", "schemas": {"Note": {}}},
    )

    line = format_event_line(event)

    assert line.split() == ["seq=4", "Note", "producer=write[01J]", "text=tides"]
```

### Content assertions

- `grep -n "^def format_event_line(event: Event) -> str:" src/substrate/cli/utils.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/cli/utils.py tests/cli/test_utils.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/cli/utils.py tests/cli/test_utils.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/cli/test_utils.py tests/cli/test_command_line.py` returns 0

## observation contract

None; no command calls the new functions yet.

## rules

- 12: uses `Event` and `ProducerRef`, which the record is written with.
- 16: the line reads named fields, not `dict[str, Any]`, and does not ask again whether they are there.
- 2, 17: both names are public, because other modules of the package import them.

## done criteria

A command that holds an `Event` can print its line.

## notes

A frame becomes an `Event` with `msgspec.convert(frame, Event)`, as `decisions_between` in `record/projections/provenance.py` does. `Record.events()` is not used for a line: it turns a lifecycle payload into its Struct, and the line lists the fields as they were written.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
