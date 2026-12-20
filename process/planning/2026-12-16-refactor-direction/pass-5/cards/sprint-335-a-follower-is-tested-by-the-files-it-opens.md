---
id: 335
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 335 — a follower is tested by the files it opens

## scope

`tests/record/test_attach.py` uses `keep_opened_segments` and `sealed_segments` in place of its own spy and its own list, and it and `test_blob_claim_check.py` import at their top.

## prerequisites

- 331 (makes `tests/record/opened_segments.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/record/opened_segments.py`, as card 331 makes it
- `tests/record/test_attach.py`
- `tests/record/test_blob_claim_check.py`

## signal contract

### Emits

- none; tests only

### Consumes

- the files under `context_files`

### Invariants

- Both files hold the tests they hold today, by the same names, with every assertion.

## artifact contract

### Files created

- none

### Files modified

- `tests/record/test_attach.py`
- `tests/record/test_blob_claim_check.py`

### Edits

**`test_attach.py`**. Old:

```python
from substrate.event import Event
from substrate.record.live import LiveRecord, attach
from substrate.record.record_reader import read_record
from substrate.runtime.execution import Runtime
from substrate.termination.recipes import threshold_count
from substrate.topology.definition import Initial, Topology
from substrate.producer.definition import Producer
```

New:

```python
from substrate.event import Event
from substrate.record import framing, record_writer
from substrate.record.live import LiveRecord, attach
from substrate.record.record_reader import read_record, sealed_segments
from substrate.runtime.execution import Runtime
from substrate.termination.recipes import threshold_count
from substrate.topology.definition import Initial, Topology
from substrate.producer.definition import Producer
from tests.record.opened_segments import keep_opened_segments
```

Old:

```python
    root.mkdir()
    from substrate.record import framing

    complete = framing.frame(
```

New:

```python
    root.mkdir()
    complete = framing.frame(
```

Old:

```python
    import substrate.record.record_writer as record_mod

    monkeypatch.setattr(record_mod, "SEGMENT_MAX_BYTES", 256)
```

New:

```python
    monkeypatch.setattr(record_writer, "SEGMENT_MAX_BYTES", 256)
```

Old:

```python
    sealed = list(root.glob("events-*.jsonl"))
    sealed = [p for p in sealed if not p.name.endswith(".open.jsonl")]
    assert len(sealed) >= 1, "test did not produce a segment roll"
```

New:

```python
    assert sealed_segments(root), "test did not produce a segment roll"
```

Old:

```python
    real_open = os.open
    seen_flags: list[int] = []

    def spy_open(path, flags, *a, **k):
        seen_flags.append(flags)
        return real_open(path, flags, *a, **k)

    monkeypatch.setattr("substrate.record.live.os.open", spy_open)
    live = attach(tmp_path / "run")
    live.read_new()
    assert seen_flags, "the follower opened at least one segment"
    write_bits = os.O_WRONLY | os.O_RDWR | os.O_APPEND | os.O_CREAT
    for f in seen_flags:
        assert f & write_bits == 0, f"follower opened a file with a write/create flag: {f:#o}"
```

New:

```python
    opened = keep_opened_segments(monkeypatch)

    attach(tmp_path / "run").read_new()

    write_bits = os.O_WRONLY | os.O_RDWR | os.O_APPEND | os.O_CREAT
    assert opened, "the follower opened no segment"
    assert [segment for segment in opened if segment.flags & write_bits] == []
```

**`test_blob_claim_check.py`**. Old:

```python
from substrate.record.record_reader import read_record, resolve_blob_payload
from substrate.runtime.execution import Runtime
```

New:

```python
from substrate.record.live import attach
from substrate.record.projections.provenance import view_at
from substrate.record.record_reader import read_record, resolve_blob_payload
from substrate.runtime.execution import Runtime
```

Old:

```python
    from substrate.record.live import attach
    from substrate.record.projections.provenance import view_at

    root = tmp_path / "run"
```

New:

```python
    root = tmp_path / "run"
```

### Content assertions

- `sh -c '! grep -nE "^    (import|from) |spy_open|record_mod" tests/record/test_attach.py tests/record/test_blob_claim_check.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/record/test_attach.py tests/record/test_blob_claim_check.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 tests/record/test_attach.py tests/record/test_blob_claim_check.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/record/test_attach.py tests/record/test_blob_claim_check.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/record/test_attach.py tests/record/test_blob_claim_check.py tests/test_structure.py` returns 0

## observation contract

None; the tests are the check.

## rules

- 12: `keep_opened_segments` of card 331, and the library's own `sealed_segments`.
- 9: imports at the top.

## done criteria

One helper of the folder stands in for `os.open`, and no import of the two files is inside a function.

## notes

The follower opens nothing but segments in `read_new`, so a helper that keeps segments alone misses no file of this record.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
