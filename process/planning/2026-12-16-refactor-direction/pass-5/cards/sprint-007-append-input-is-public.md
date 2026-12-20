---
id: 007
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 007 — `append_input` is public

## scope

`substrate` exports `append_input`, and `docs/api.md` describes it and what `Runtime.start_producer` returns and raises.

## prerequisites

- 002 (changes `src/substrate/__init__.py`)
- 004 (what `start_producer` returns)
- 006

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/__init__.py`, as card 002 leaves it
- `src/substrate/topology/at_rest.py`
- `docs/api.md`
- `tests/test_public_api.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Every name of `substrate.__all__` stays.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/__init__.py`
- `docs/api.md`

### Edits

Each old text stands once in its file. Line numbers are those at `de6c351f`.

**`src/substrate/__init__.py`**, lines 79–80. Old:

```python
from .termination.policy import Decision, TerminationPolicy, quiescence
from .topology.builder import TopologyBuilder
```

New:

```python
from .termination.policy import Decision, TerminationPolicy, quiescence
from .topology.at_rest import append_input
from .topology.builder import TopologyBuilder
```

**`src/substrate/__init__.py`**, line 230. Old:

```python
    "append_at_rest",
```

New:

```python
    "append_at_rest",
    "append_input",
```

**`docs/api.md`**, line 123, inside the paragraph. Old:

```
`start_producer(initial)` starts a declared Producer from outside the run, such as one that `input_producer` makes; `cancel_producer(instance)`
```

New:

```
`start_producer(initial)` starts a declared Producer from outside the run, such as one that `input_producer` makes, and returns its instance, which stands on its events in the record; an input that cannot be recorded raises `RegistrationError`. `cancel_producer(instance)`
```

**`docs/api.md`**, lines 135–141, the first words of the section. Old:

```
### `append_at_rest`

```python
append_at_rest(record_root, event) -> int
```

Deprecated: use `Topology.resume` with an `input_producer`. Append an application event
```

New:

```
### `append_input`

```python
append_input(record_root, initial) -> int
```

Append an event from outside to a record whose run is paused or finalised and that has no live writer, and return the `seq` of the event. `initial` is an `Initial` of an `input_producer`: `append_input(record_root, Initial(messages, Message(...)))`. The record gets what a live run would write for it: the `TriggerFired` and `ProducerStarted` of that Producer, its event and its `ProducerCompleted`. After a pause the pause is stated again; after a `RunFinalised` the next run's `RunStarted` comes first, and a pause last. It takes the record's lock first, so it never overlaps a Runtime. Raises `RecordNotAtRestError` when there is no record, or its last event is neither a pause nor `RunFinalised`, and `RegistrationError` for an input that cannot be recorded. `Topology.resume` goes on with the run.

### `append_at_rest`

```python
append_at_rest(record_root, event) -> int
```

Deprecated: use `append_input`. Append an application event
```

**`docs/api.md`**, line 335, inside the paragraph. Old:

```
during a run, or `topology.resume(record_root, Initial(messages, Message(...)))` after a pause.
```

New:

```
during a run, `topology.resume(record_root, Initial(messages, Message(...)))` after a pause, or `append_input(record_root, Initial(messages, Message(...)))` while no run goes on.
```

**`docs/api.md`**, line 761, the end of the paragraph on `SegmentDamagedError`. Old:

```
Raised by `read_record`, `Runtime.run` and `Runtime.resume` on an existing record, and `append_at_rest` for the open segment.
```

New:

```
Raised by `read_record`, `Runtime.run` and `Runtime.resume` on an existing record, and `append_input` and `append_at_rest` for the open segment.
```

**`docs/api.md`**, line 809. Old:

```
Deprecated with `append_at_rest`. Appending to a record at rest found no record, or one whose last frame is not a pause. A run is live there, its writer died mid-run, or it finalised; nothing follows `RunFinalised`.
```

New:

```
`append_input` found no record, or one whose last event is neither a pause nor `RunFinalised`: a run is live there, or its writer died mid-run.
```

**`docs/api.md`**, line 817. Old:

```
A topology is malformed, raised at build time before any run; also raised for an external event whose kind is reserved or whose payload is not canonical.
```

New:

```
A topology is malformed, raised at build time before any run; also raised by `Runtime.start_producer` and `append_input` for an input that cannot be recorded, and for an external event whose kind is reserved or whose payload is not canonical.
```

### Content assertions

- `grep -q '^### .append_input.$' docs/api.md`
- `grep -q 'and .append_input. and .append_at_rest. for the open segment' docs/api.md`
- `uv run --locked --extra dev --python 3.12 python -c 'import substrate; from substrate.topology.at_rest import append_input; assert substrate.append_input is append_input; assert "append_input" in substrate.__all__'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_public_api.py tests/test_structure.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 5: the package states its public names.

## done criteria

`from substrate import append_input` works, and the page of the API says what it does.

## notes

`tests/test_public_api.py` compares the headings of `docs/api.md` with `substrate.__all__`, so the two files change together.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
