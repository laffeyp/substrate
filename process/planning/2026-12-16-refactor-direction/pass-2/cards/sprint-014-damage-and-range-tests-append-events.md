---
id: 014
status: pending
phase: 2
pass_kind: architecture
---

# Sprint 014 — the damage and range tests append Events

## scope

`tests/record/test_damage_inside_a_record.py` and `tests/record/test_read_range.py` give `RecordWriter.append` and `frame` an `Event`, not a dict.

## prerequisites

- 013 (lets `RecordWriter.append` take an Event)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-2/FORM.md`, §1
- `tests/record/test_damage_inside_a_record.py`
- `tests/record/test_read_range.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Every assertion of the tests stays as it is. What they read back is still a dict.

## artifact contract

### Files created

- none

### Files modified

- `tests/record/test_damage_inside_a_record.py`
- `tests/record/test_read_range.py`

### Edits

**`tests/record/test_damage_inside_a_record.py`**, lines 12–13. Old:

```python
import substrate.record.record_writer as record_writer
from substrate.exceptions import CRCMismatchError
```

New:

```python
import substrate.record.record_writer as record_writer
from substrate.event import Event
from substrate.exceptions import CRCMismatchError
```

**`tests/record/test_damage_inside_a_record.py`**, lines 33–41 before the edit above. Old:

```python
def _envelope(seq: int) -> dict[str, Any]:
    return {
        "seq": seq,
        "kind": "K",
        "schema": "K@1",
        "producer": None,
        "t": float(seq),
        "payload": {"n": seq},
    }
```

New:

```python
def _event(seq: int) -> Event:
    return Event(seq=seq, kind="K", schema="K@1", producer=None, t=float(seq), payload={"n": seq})
```

**`tests/record/test_damage_inside_a_record.py`**, line 66 before the edits above. Old:

```python
        writer.append(_envelope(seq))
```

New:

```python
        writer.append(_event(seq))
```

**`tests/record/test_damage_inside_a_record.py`**, line 209. Old:

```python
    unfinished = framing.frame(_envelope(4))[:-9]
```

New:

```python
    unfinished = framing.frame(_event(4))[:-9]
```

**`tests/record/test_damage_inside_a_record.py`**, line 214. Old:

```python
    hot.write_bytes(hot.read_bytes()[: -len(unfinished)] + framing.frame(_envelope(4)))
```

New:

```python
    hot.write_bytes(hot.read_bytes()[: -len(unfinished)] + framing.frame(_event(4)))
```

**`tests/record/test_damage_inside_a_record.py`**, line 226. Old:

```python
    hot.write_bytes(hot.read_bytes() + framing.frame(_envelope(5)))
```

New:

```python
    hot.write_bytes(hot.read_bytes() + framing.frame(_event(5)))
```

**`tests/record/test_damage_inside_a_record.py`**, line 245. Old:

```python
    line_bytes = len(framing.frame(_envelope(0)))
```

New:

```python
    line_bytes = len(framing.frame(_event(0)))
```

**`tests/record/test_read_range.py`**, lines 12–34. Old:

```python
from substrate.record.record_reader import read_range
from substrate.exceptions import RecordGapError
from substrate.record import record_reader as reader_mod
from substrate.record import record_writer as record_mod
from substrate.record.record_reader import read_record, sealed_segments
from substrate.record.record_writer import RecordWriter


def _write(root: Path, n: int, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(record_mod, "SEGMENT_MAX_BYTES", 600)
    rec = RecordWriter(root)
    for seq in range(n):
        rec.append(
            {
                "seq": seq,
                "kind": "Note",
                "schema": "Note@1",
                "t": 0.0,
                "producer": None,
                "payload": {"i": seq, "text": "word " * 10},
            }
        )
    rec.close()
```

New:

```python
from substrate.event import Event
from substrate.record.record_reader import read_range
from substrate.exceptions import RecordGapError
from substrate.record import record_reader as reader_mod
from substrate.record import record_writer as record_mod
from substrate.record.record_reader import read_record, sealed_segments
from substrate.record.record_writer import RecordWriter


def _note(seq: int, words: int) -> Event:
    return Event(
        seq=seq,
        kind="Note",
        schema="Note@1",
        producer=None,
        t=0.0,
        payload={"i": seq, "text": "word " * words},
    )


def _write(root: Path, n: int, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(record_mod, "SEGMENT_MAX_BYTES", 600)
    rec = RecordWriter(root)
    for seq in range(n):
        rec.append(_note(seq, words=10))
    rec.close()
```

**`tests/record/test_read_range.py`**, lines 80–91 before the edit above. Old:

```python
    for seq in range(20_000):
        rec.append(
            {
                "seq": seq,
                "kind": "Note",
                "schema": "Note@1",
                "t": 0.0,
                "producer": None,
                "payload": {"i": seq, "text": "word " * 20},
            }
        )
    rec.close()
```

New:

```python
    for seq in range(20_000):
        rec.append(_note(seq, words=20))
    rec.close()
```

### Content assertions

- `sh -c '! grep -n "_envelope(\|\"schema\":" tests/record/test_damage_inside_a_record.py tests/record/test_read_range.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/record/test_damage_inside_a_record.py tests/record/test_read_range.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/record/test_damage_inside_a_record.py tests/record/test_read_range.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/record/test_damage_inside_a_record.py tests/record/test_read_range.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 12: the two literals of `test_read_range.py` become one function, `def _note(seq: int, words: int) -> Event:`.
- 16: the tests build the real type, `Event(…)`.

## done criteria

Neither file builds an envelope dict.

## notes

`Any` is still used in both files, in the types of `counting` and `spy`.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
