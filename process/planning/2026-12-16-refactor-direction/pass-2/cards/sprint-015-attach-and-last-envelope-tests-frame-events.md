---
id: 015
status: pending
phase: 2
pass_kind: architecture
---

# Sprint 015 — the attach and last-envelope tests frame Events

## scope

`tests/record/test_attach.py` and `tests/record/test_read_last_envelope.py` give `frame` an `Event`, not a dict.

## prerequisites

- 012 (lets `frame` take an Event)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-2/FORM.md`, §1
- `tests/record/test_attach.py`
- `tests/record/test_read_last_envelope.py`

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

- `tests/record/test_attach.py`
- `tests/record/test_read_last_envelope.py`

### Edits

**`tests/record/test_attach.py`**, lines 9–10. Old:

```python
from substrate.record.live import LiveRecord, attach
from substrate.record.record_reader import read_record
```

New:

```python
from substrate.event import Event
from substrate.record.live import LiveRecord, attach
from substrate.record.record_reader import read_record
```

**`tests/record/test_attach.py`**, lines 58–60 before the edit above. Old:

```python
    complete = framing.frame(
        {"seq": 0, "kind": "X", "schema": "X@1", "producer": None, "t": 1.0, "payload": {"n": 1}}
    )
```

New:

```python
    complete = framing.frame(
        Event(seq=0, kind="X", schema="X@1", producer=None, t=1.0, payload={"n": 1})
    )
```

**`tests/record/test_attach.py`**, lines 66–68 before the edits above. Old:

```python
    rest = framing.frame(
        {"seq": 1, "kind": "X", "schema": "X@1", "producer": None, "t": 2.0, "payload": {"n": 2}}
    )
```

New:

```python
    rest = framing.frame(
        Event(seq=1, kind="X", schema="X@1", producer=None, t=2.0, payload={"n": 2})
    )
```

**`tests/record/test_read_last_envelope.py`**, line 12. Old:

```python
from substrate.record.record_reader import read_last_envelope, read_record
```

New:

```python
from substrate.event import Event
from substrate.record.record_reader import read_last_envelope, read_record
```

**`tests/record/test_read_last_envelope.py`**, lines 53–70 before the edit above. Old:

```python
def _env(seq: int, text: str) -> dict:
    return {
        "seq": seq,
        "kind": "X",
        "payload": {"text": text},
        "producer": None,
        "schema": "X@1",
        "t": 0.0,
    }


def test_a_frame_longer_than_the_first_window(tmp_path: Path) -> None:
    root = tmp_path / "run.record"
    root.mkdir()
    big = "z" * (200 * 1024)
    (root / "events-000001.open.jsonl").write_bytes(
        framing.frame(_env(0, "a")) + framing.frame(_env(1, big))
    )
```

New:

```python
def _event(seq: int, text: str) -> Event:
    return Event(seq=seq, kind="X", schema="X@1", producer=None, t=0.0, payload={"text": text})


def test_a_frame_longer_than_the_first_window(tmp_path: Path) -> None:
    root = tmp_path / "run.record"
    root.mkdir()
    big = "z" * (200 * 1024)
    (root / "events-000001.open.jsonl").write_bytes(
        framing.frame(_event(0, "a")) + framing.frame(_event(1, big))
    )
```

### Content assertions

- `sh -c '! grep -n "_env(\|\"schema\":" tests/record/test_attach.py tests/record/test_read_last_envelope.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/record/test_attach.py tests/record/test_read_last_envelope.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/record/test_attach.py tests/record/test_read_last_envelope.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/record/test_attach.py tests/record/test_read_last_envelope.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 16: the tests build the real type, `Event(…)`.

## done criteria

Neither file builds an envelope dict.

## notes

None.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
