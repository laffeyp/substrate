---
id: 037
status: pending
phase: 2
pass_kind: architecture
---

# Sprint 037 — Event.from_envelope goes

## scope

`Event.from_envelope` and the `NOTE` above it are deleted, with the assertion that tests the method. `msgspec.convert(frame, Event)` is the one way a frame becomes an Event.

## prerequisites

- 007 (changes `tests/runtime/test_runtime_liveness.py`)
- 016, 017, 026 (take every call in the library away)
- 032 (changes `event/event.py`)
- 036 (covers the Producer of a decoded Event)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-2/FORM.md`, §1 and gate 1
- `src/substrate/event/event.py`
- `tests/runtime/test_runtime_liveness.py`
- `tests/record/test_record_read_model.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `Event` keeps its fields, their order and its constructor.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/event/event.py`
- `tests/runtime/test_runtime_liveness.py`

### Edits

**`src/substrate/event/event.py`**, line 3. Old:

```python
"""The Event, the references it carries, its envelope, and the Subscription that matches it."""
```

New:

```python
"""The Event, the references it carries, and the Subscription that matches it."""
```

**`src/substrate/event/event.py`**, lines 23–53. Old:

```python
class Event(Struct, frozen=True):
    seq: int
    kind: str
    schema: str
    producer: ProducerRef | None
    t: float
    payload: Any

    # NOTE: this envelope thing is silly... its cruft on top of the idea of just passing around type
    # data It's totally uneccessary.
    @classmethod
    def from_envelope(cls, envelope: dict[str, Any]) -> Event:
        producer_fields = envelope.get("producer")
        producer = (
            ProducerRef(
                kind=str(producer_fields.get("kind", "")),
                instance=str(producer_fields.get("instance", "")),
                parent=producer_fields.get("parent"),
            )
            if isinstance(producer_fields, dict)
            else None
        )
        return cls(
            seq=int(envelope["seq"]),
            kind=str(envelope["kind"]),
            schema=str(envelope.get("schema", "")),
            producer=producer,
            t=float(envelope.get("t", 0.0)),
            payload=envelope.get("payload"),
        )
```

New:

```python
class Event(Struct, frozen=True):
    seq: int
    kind: str
    schema: str
    producer: ProducerRef | None
    t: float
    payload: Any
```

**`tests/runtime/test_runtime_liveness.py`**, lines 135–145, the end of `test_one_subscription_rule`. Old:

```python
    bare = Event(seq=1, kind="Note", schema="Note@1", producer=None, t=0.0, payload={})
    assert not Subscription(producers=frozenset({"writer"})).matches(bare)
    env = {
        "seq": 0,
        "kind": "Note",
        "schema": "Note@1",
        "t": 0.0,
        "payload": {},
        "producer": {"kind": "writer", "instance": "i-1", "parent": None},
    }
    assert Event.from_envelope(env) == event
```

New:

```python
    bare = Event(seq=1, kind="Note", schema="Note@1", producer=None, t=0.0, payload={})
    assert not Subscription(producers=frozenset({"writer"})).matches(bare)
```

### Content assertions

- `sh -c '! git grep -n "from_envelope\|build_envelope\|append_envelope" -- src tests research scripts docs'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/event/event.py tests/runtime/test_runtime_liveness.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --select ANN401 src/substrate/event/event.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/event/event.py tests/runtime/test_runtime_liveness.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/event tests/runtime/test_runtime_liveness.py tests/record/test_record_read_model.py tests/record/test_record_sources_agree.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 11: the second way to decode a frame is deleted.
- 21: `test_one_subscription_rule` checks the one behavior it is named for.

## done criteria

Gate 1 of the form holds for the three envelope names.

## notes

Decoding a frame into an Event through the form that remains is covered by `test_events_are_typed_in_seq_order_and_match_the_dicts` in `tests/record/test_record_read_model.py`, which compares all six fields of every Event of a committed record with its frame, and for `decisions_between` by `tests/record/test_record_sources_agree.py`.

`event/event.py` is finished here. The `NOTE` on `Subscription` stays; pass 3 takes that class.

From this commit until card 038 is committed, `tests/orchestration/session/test_turn_state_advance.py` of substrate-ui fails.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
