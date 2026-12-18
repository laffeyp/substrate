---
id: 017
status: pending
phase: 2
pass_kind: architecture
---

# Sprint 017 — finish the provenance projection

## scope

In `record/projections/provenance.py`, `decisions_between` decodes a frame with `msgspec.convert(frame, Event)` and asks `is_reserved` whether it is a lifecycle frame, and `view_at` returns `object`.

## prerequisites

- none

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-2/FORM.md`, §1, §6, §7
- `src/substrate/record/projections/provenance.py`
- `src/substrate/event/event.py`
- `docs/api.md`, lines 501–515

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `decisions_between` gives the same Events, with their payloads as the record holds them.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/record/projections/provenance.py`
- `docs/api.md`

### Edits

**`src/substrate/record/projections/provenance.py`**, lines 9–12. Old:

```python
from typing import Any

from ...event import Event
from ...exceptions import ProducerNotFound, SequenceOutOfRange
```

New:

```python
from typing import Any

import msgspec

from ...event import Event
from ...event.kinds import is_reserved
from ...exceptions import ProducerNotFound, SequenceOutOfRange
```

**`src/substrate/record/projections/provenance.py`**, lines 40–42 before the edit above. Old:

```python
def view_at(
    record: Record | Path | str | Iterable[dict[str, Any]], seq: int, view: ViewShape
) -> Any:
```

New:

```python
def view_at(
    record: Record | Path | str | Iterable[dict[str, Any]], seq: int, view: ViewShape
) -> object:
```

**`src/substrate/record/projections/provenance.py`**, lines 58–68 before the edits above. Old:

```python
def decisions_between(
    record: Record | Path | str | Iterable[dict[str, Any]], a: int, b: int
) -> tuple[Any, ...]:
    if a > b:
        raise SequenceOutOfRange(f"decisions_between: a={a} > b={b}")
    out: list[Any] = []
    for envelope in Record.of(record).events_raw():
        s = int(envelope.get("seq", -1))
        if a <= s <= b and str(envelope.get("kind", "")).startswith("substrate."):
            out.append(Event.from_envelope(envelope))
    return tuple(out)
```

New:

```python
def decisions_between(
    record: Record | Path | str | Iterable[dict[str, Any]], a: int, b: int
) -> tuple[Event, ...]:
    if a > b:
        raise SequenceOutOfRange(f"decisions_between: a={a} > b={b}")
    return tuple(
        msgspec.convert(frame, Event)
        for frame in Record.of(record).events_raw()
        if a <= frame["seq"] <= b and is_reserved(frame["kind"])
    )
```

**`docs/api.md`**, line 504. Old:

```python
view_at(record, seq, view) -> Any
```

New:

```python
view_at(record, seq, view) -> object
```

### Content assertions

- `sh -c '! grep -n "from_envelope\|\"substrate\.\"" src/substrate/record/projections/provenance.py'`
- `grep -q "^view_at(record, seq, view) -> object$" docs/api.md`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/record/projections/provenance.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --select ANN401 src/substrate/record/projections/provenance.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/record/projections/provenance.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_public_api.py tests/record/test_inspect.py tests/record/test_record_sources_agree.py tests/record/test_blob_claim_check.py tests/conformance/test_conformance.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 12: msgspec decodes and `is_reserved` decides, `if a <= frame["seq"] <= b and is_reserved(frame["kind"])`.
- 16: the result is named for what it holds, `tuple[Event, ...]`.

## done criteria

The module is finished: no envelope helper, no written-out prefix, no `Any` in a signature but for a frame as written.

## notes

`view_at` returns whatever the caller's View returns from `value()`. The form leaves `ViewShape` as it is for pass 3, so the View's value type cannot be a type parameter here; the result is any value at all, `object`, the fourth answer of §7. Its callers in the library, `conformance/record_checks.py:92–99`, compare the result and print it.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
