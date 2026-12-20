---
id: 332
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 332 — an opened record is read once, seen from outside

## scope

The two tests that ask how often a `Record` reads its file count the segments opened, and no longer replace the private `_read_record_raw`.

## prerequisites

- 331 (makes `tests/record/opened_segments.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/record/opened_segments.py`, as card 331 makes it
- `tests/record/test_record_read_model.py`
- `tests/record/test_record_sources_agree.py`

## signal contract

### Emits

- none; tests only

### Consumes

- the files under `context_files`

### Invariants

- Each test makes the calls it makes today and asserts one read.

## artifact contract

### Files created

- none

### Files modified

- `tests/record/test_record_read_model.py`
- `tests/record/test_record_sources_agree.py`

### Edits

**`test_record_read_model.py`**. Old:

```python
import substrate.record.read_model as read_model
from substrate.record.record_reader import read_record
```

New:

```python
from substrate.record.record_reader import read_record
```

Old:

```python
from substrate.event import Event
from tests.record.record_topologies import TOPOLOGIES, committed_record
```

New:

```python
from substrate.event import Event
from tests.record.opened_segments import keep_opened_segments
from tests.record.record_topologies import TOPOLOGIES, committed_record
```

Old:

```python
    calls = []
    real = read_model._read_record_raw

    def counting(root, **kw):
        calls.append(root)
        return real(root, **kw)

    monkeypatch.setattr(read_model, "_read_record_raw", counting)
    record = Record.open(CI_RECORD)
```

New:

```python
    opened = keep_opened_segments(monkeypatch)

    record = Record.open(CI_RECORD)
```

Old:

```python
    list(record.events_raw())
    assert len(calls) == 1
```

New:

```python
    list(record.events_raw())

    assert len(opened) == 1
```

**`test_record_sources_agree.py`**. Old:

```python
import substrate.record.read_model as read_model
from substrate.record.record_reader import read_record
```

New:

```python
from substrate.record.record_reader import read_record
```

Old:

```python
from substrate.record.read_model import Record
from tests.record.record_topologies import TOPOLOGIES, committed_record
```

New:

```python
from substrate.record.read_model import Record
from tests.record.opened_segments import keep_opened_segments
from tests.record.record_topologies import TOPOLOGIES, committed_record
```

Old:

```python
    path = RECORDS[0]
    reads: list[object] = []
    real = read_model._read_record_raw

    def counting(root, **kw):  # type: ignore[no-untyped-def]
        reads.append(root)
        return real(root, **kw)

    monkeypatch.setattr(read_model, "_read_record_raw", counting)
    rec = Record.open(path)
    run_graph(rec)
    replay(rec, "2")
    view_at(rec, 3, KindCount("substrate.TriggerFired"))
    decisions_between(rec, 0, 9)
    assert len(reads) == 1
```

New:

```python
    opened = keep_opened_segments(monkeypatch)

    rec = Record.open(RECORDS[0])
    run_graph(rec)
    replay(rec, "2")
    view_at(rec, 3, KindCount("substrate.TriggerFired"))
    decisions_between(rec, 0, 9)

    assert len(opened) == 1
```

### Content assertions

- `sh -c '! grep -n "_read_record_raw" tests/record/test_record_read_model.py tests/record/test_record_sources_agree.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/record/test_record_read_model.py tests/record/test_record_sources_agree.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 tests/record/test_record_read_model.py tests/record/test_record_sources_agree.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/record/test_record_read_model.py tests/record/test_record_sources_agree.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/record/test_record_read_model.py tests/record/test_record_sources_agree.py tests/test_structure.py` returns 0

## observation contract

None; the tests are the check.

## rules

- 21: how often a file is opened is seen from outside; which function opens it is not asked.
- 12: `keep_opened_segments` of card 331.

## done criteria

Neither test names a private function of the library.

## notes

Each committed record has one segment, `events-000001.open.jsonl`, so one read opens one segment.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
