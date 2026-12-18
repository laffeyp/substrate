---
id: 032
status: pending
phase: 2
pass_kind: architecture
---

# Sprint 032 — build_envelope goes

## scope

`build_envelope` is deleted from `event/event.py` and from the face of `event/`. Nothing calls it.

## prerequisites

- 018 (the Bus stops calling it)
- 020 (`append_at_rest` stops calling it)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-2/FORM.md`, §1
- `src/substrate/event/event.py`
- `src/substrate/event/__init__.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `Event`, `ProducerRef`, `BlobRef` and `Subscription` do not change.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/event/event.py`
- `src/substrate/event/__init__.py`

### Edits

**`src/substrate/event/event.py`**, lines 67–86, the end of the file. Old:

```python
        p = event.producer
        return p is not None and (p.kind in self.producers or p.instance in self.producers)


def build_envelope(
    seq: int,
    kind: str,
    schema: str,
    producer: dict[str, Any] | None,
    t: float,
    payload: Any,
) -> dict[str, Any]:
    return {
        "seq": seq,
        "kind": kind,
        "schema": schema,
        "producer": producer,
        "t": t,
        "payload": payload,
    }
```

New:

```python
        p = event.producer
        return p is not None and (p.kind in self.producers or p.instance in self.producers)
```

**`src/substrate/event/__init__.py`**, line 5. Old:

```python
from .event import BlobRef, Event, ProducerRef, Subscription, build_envelope
```

New:

```python
from .event import BlobRef, Event, ProducerRef, Subscription
```

**`src/substrate/event/__init__.py`**, in `__all__` as card 002 leaves it. Old:

```python
    "TriggerManifest",
    "build_envelope",
```

New:

```python
    "TriggerManifest",
```

### Content assertions

- `sh -c '! git grep -n "build_envelope" -- src tests research scripts docs'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/event` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --select ANN401 src/substrate/event` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/event` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py tests/event tests/runtime/test_runtime_liveness.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 11: code nobody uses is deleted.

## done criteria

The name is gone from the library.

## notes

The form removes `Event.from_envelope` and the `NOTE` above it too. This card does not: the tests of substrate-ui call `Event.from_envelope` at `tests/orchestration/session/test_turn_state_advance.py:161,204,210,219`, and gate 6 of the form has those tests pass with no change to substrate-ui. After cards 016, 017 and 026 nothing in `src/substrate` calls it. The deck reports the point. Its test, `tests/runtime/test_runtime_liveness.py:145`, stays with it.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
