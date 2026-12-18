---
id: 016
status: pending
phase: 2
pass_kind: architecture
---

# Sprint 016 — Record.events decodes a frame with msgspec

## scope

Finish `record/read_model.py`: `Record.events` turns a frame into an Event with `msgspec.convert(frame, Event)` and sets the typed payload with `msgspec.structs.replace`. The module imports the lifecycle names from `event/lifecycle.py`, and `_typed` takes and returns `object`.

## prerequisites

- 003 (leaves one definition of each Struct)
- 010, 011 (make the tests' frames whole)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-2/FORM.md`, §1, §2, §7
- `src/substrate/record/read_model.py`
- `src/substrate/event/event.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The same Events for every record. `events_raw`, `runs` and `RunSpan.frames` still give dicts.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/record/read_model.py`

### Edits

**`src/substrate/record/read_model.py`**, lines 22–24. Old:

```python
)
from ..exceptions import ProducerNotFound
from ..runtime.lifecycle_events import (
    INITIAL_TRIGGER_ID,
    LIFECYCLE_STRUCT_BY_KIND,
    ProducerStarted,
    TopologyManifest,
    TriggerFired,
)
from .exceptions import RecordIncompleteError, UnsupportedFrameVersion
```

New:

```python
)
from ..event.lifecycle import (
    INITIAL_TRIGGER_ID,
    LIFECYCLE_STRUCT_BY_KIND,
    ProducerStarted,
    TopologyManifest,
    TriggerFired,
)
from ..exceptions import ProducerNotFound
from .exceptions import RecordIncompleteError, UnsupportedFrameVersion
```

**`src/substrate/record/read_model.py`**, line 86. Old:

```python
def _typed(kind: str, schema: str, payload: Any) -> Any:
```

New:

```python
def _typed(kind: str, schema: str, payload: object) -> object:
```

**`src/substrate/record/read_model.py`**, lines 120–133. Old:

```python
    def events(self, *, resolve_blobs: bool = True) -> Iterator[Event]:
        for env in self._frames:
            event = Event.from_envelope(env)
            payload = event.payload
            if resolve_blobs and self.root is not None:
                payload = resolve_blob_payload(payload, self.root)
            yield Event(
                seq=event.seq,
                kind=event.kind,
                schema=event.schema,
                producer=event.producer,
                t=event.t,
                payload=_typed(event.kind, event.schema, payload),
            )
```

New:

```python
    def events(self, *, resolve_blobs: bool = True) -> Iterator[Event]:
        for frame in self._frames:
            event = msgspec.convert(frame, Event)
            payload = event.payload
            if resolve_blobs and self.root is not None:
                payload = resolve_blob_payload(payload, self.root)
            yield msgspec.structs.replace(event, payload=_typed(event.kind, event.schema, payload))
```

### Content assertions

- `sh -c '! grep -n "from_envelope\|lifecycle_events" src/substrate/record/read_model.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/record/read_model.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --select ANN401 src/substrate/record/read_model.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/record/read_model.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/record tests/tools/test_inspect_record.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 12: msgspec does the decoding and the copy, `msgspec.convert(frame, Event)` and `msgspec.structs.replace(event, payload=…)`.
- 16: a frame is checked once, where it becomes an Event.

## done criteria

`read_model.py` uses neither `from_envelope` nor the old lifecycle path.

## notes

`msgspec.convert` in its default strict mode accepts an `int` where the field is a `float`, which `t` needs: the canonical encoding writes `1.0` as `1`. A field the Struct does not name is ignored. The one difference is a frame with no `schema`, `producer` or `t`: `from_envelope` filled them, `convert` raises `ValidationError`. The writer has always written all six.

Before this card, importing `record/` ran `runtime/__init__.py` through this module; after it, `record/` imports nothing from `runtime/` but for `projections/graph.py`, which imports `runtime.run_result`, and the face of `record/` does not import `projections/`.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
