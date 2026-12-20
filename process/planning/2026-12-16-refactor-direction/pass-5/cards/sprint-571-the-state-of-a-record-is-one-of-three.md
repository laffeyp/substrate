---
id: 571
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 571 — the state of a record is one of three

*Committed in substrate-ui.*

## scope

`record_state` in `topologies/session/session_management/session_catalog/record_status.py` gives a `RecordState`, an enum of the three words it gave, and the dispatcher compares with its members. What the last event of a record says of its session, and whether a message counts as a turn, are each a function.

## prerequisites

- 447 (leaves the dispatcher this card quotes)
- 553 (writes the face that gains the name)
- 569

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `topologies/session/session_management/session_catalog/record_status.py`
- `topologies/session/turn_execution/dispatcher.py`, as card 447 leaves it, `_is_fresh`
- `tests/orchestration/registry/test_lazy_turn_index.py`, `test_boot_scan_restart.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- A record that cannot be read is `TORN` to a turn and `INTERRUPTED` to the boot scan.
- The turns of a record that breaks in the middle are the messages read before the break.
- `read_record` and `resolve_blob_payload` stay names of the module; tests replace them.

## artifact contract

### Files created

- none

### Files modified

- `topologies/session/session_management/session_catalog/record_status.py`
- `topologies/session/turn_execution/dispatcher.py`
- `topologies/session/session_management/session_catalog/__init__.py`, one name
- `WORKING_AGREEMENT.md`, one row

### Edits

1. **`record_status.py`**, from `def record_state` to the end of the file. New:

```python
class RecordState(StrEnum):
    EMPTY = "empty"
    TORN = "torn"
    HAS_ENVELOPES = "has_envelopes"


def record_state(record_root: Path) -> tuple[RecordState, BaseException | None]:
    if not record_root.exists():
        return RecordState.EMPTY, None
    if read_first_envelope(record_root) is not None:
        return RecordState.HAS_ENVELOPES, None
    try:
        holds_any = any(True for _ in read_record(record_root))
    except Exception as exc:  # noqa: BLE001 — whatever stops the read is the cause of a torn record
        return RecordState.TORN, exc
    return (RecordState.HAS_ENVELOPES if holds_any else RecordState.EMPTY), None


def scan_record_status(record_root: Path) -> SessionStatus:
    if not record_root.exists():
        return SessionStatus.PARKED
    if has_torn_tail(record_root):
        return SessionStatus.INTERRUPTED
    try:
        envelopes = list(read_record(record_root))
    except Exception:  # noqa: BLE001 — a corrupt record is a real state, not a crash
        return SessionStatus.INTERRUPTED
    return _status_after(envelopes[-1]) if envelopes else SessionStatus.INTERRUPTED


def _status_after(last: dict[str, Any]) -> SessionStatus:
    if last_run_finalised(last):
        return SessionStatus.ENDED
    payload = last.get("payload")
    if (
        last.get("kind") == TERMINATION_MATCHED
        and isinstance(payload, dict)
        and payload.get("decision") == Decision.PAUSE_AWAIT_INPUT.value
    ):
        return SessionStatus.PARKED
    return SessionStatus.INTERRUPTED


def next_turn_index_from_record(record_root: Path) -> int:
    if not record_root.exists():
        return 0
    live = 0
    try:
        for envelope in read_record(record_root, resolve_blobs=False):
            live += _is_live_message(envelope, record_root)
    except Exception:  # noqa: BLE001, S110 — mid-write record or torn tail: the messages read so far are counted; boot_scan sees the state one step later.
        pass
    return live


def _is_live_message(envelope: dict[str, Any], record_root: Path) -> bool:
    if envelope.get("kind") != UserMessage.__name__:
        return False
    payload = resolve_blob_payload(envelope.get("payload") or {}, record_root)
    return not (
        isinstance(payload, dict) and payload.get("slash_source") == CONTINUED_SLASH_SOURCE
    )
```

2. Its imports. Old:

```python
from pathlib import Path

from substrate import (
```

New:

```python
from enum import StrEnum
from pathlib import Path
from typing import Any

from substrate import (
```

3. **`dispatcher.py`**, in its imports. Old:

```python
from topologies.session.session_management.session_catalog.record_status import record_state
```

New:

```python
from topologies.session.session_management.session_catalog.record_status import RecordState
from topologies.session.session_management.session_catalog.record_status import record_state
```

In `_is_fresh`. Old:

```python
        if state == "torn":
```

New:

```python
        if state is RecordState.TORN:
```

Old:

```python
        return state == "empty"
```

New:

```python
        return state is RecordState.EMPTY
```

4. **`session_catalog/__init__.py`**. Old:

```python
from topologies.session.session_management.session_catalog.record_status import (
    next_turn_index_from_record,
```

New:

```python
from topologies.session.session_management.session_catalog.record_status import (
    RecordState,
    next_turn_index_from_record,
```

Old:

```python
    "NameIndex",
    "SessionCatalog",
```

New:

```python
    "NameIndex",
    "RecordState",
    "SessionCatalog",
```

5. **`WORKING_AGREEMENT.md`**, the row of the module. Old:

```
| A record's status: `record_state` (empty, torn or holding envelopes),
```

New:

```
| A record's status: `record_state` (a `RecordState`: empty, torn or holding envelopes),
```

6. `uv run --project . ruff format topologies/session/session_management/session_catalog/record_status.py`

### Content assertions

- `sh -c '! grep -nE "\"(torn|empty)\"" topologies/session/turn_execution/dispatcher.py'`

### Command exit codes

- `uv run --project . ruff check topologies` returns 0
- `uv run --project . ruff format --check topologies` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,ANN401,N801,N802,N806,BLE001,S110 topologies/session/session_management/session_catalog/record_status.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check topologies/session/session_management/session_catalog/record_status.py topologies/session/turn_execution/dispatcher.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/registry tests/orchestration/turns tests/test_session_registry_first_turn_uses_run.py tests/test_session_registry_boot_scan_preserves_ended.py tests/test_damage_inside_a_record.py tests/orchestration/test_modules_import_alone.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. `test_damage_inside_a_record.py` starts a turn on a torn record, and `test_lazy_turn_index.py` counts the messages of a record and the blobs opened for it.

## rules

- 14: reading the record and judging its last event are two functions.
- 16: a fixed set of words is an enum, and its reader compares with the members.

## done criteria

No module compares the state of a record with a word of its own.

## notes

`RecordState` is a string, so the test that compares it with `"has_envelopes"` holds. The three lines that catch every error stay with their reasons: a record may be damaged in a way no list of errors names, and each has an answer.

A `True` counts as one in the sum of the live messages.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One module, its reader and its face, one concept.
