---
id: 336
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 336 — each frame is checked by itself

## scope

The four events whose frames are compared with a full encoding are four cases of one test in `test_framing.py`, the first envelope of a record and of no record are two tests in `test_read_first_envelope.py`, and both files import at their top.

## prerequisites

- none

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/record/test_framing.py`
- `tests/record/test_read_first_envelope.py`

## signal contract

### Emits

- none; tests only

### Consumes

- the files under `context_files`

### Invariants

- The four events are the ones of today, and each is checked by both assertions.

## artifact contract

### Files created

- none

### Files modified

- `tests/record/test_framing.py`
- `tests/record/test_read_first_envelope.py`

### Edits

**`test_framing.py`**. Old:

```python
import msgspec
import pytest
from hypothesis import given
from hypothesis import strategies as st

import substrate.record.framing as framing
from substrate.event import Event, ProducerRef
```

New:

```python
import msgspec
import pytest
import rfc8785
from hypothesis import given
from hypothesis import strategies as st

import substrate.record.framing as framing
from substrate.encoding import to_canonical_builtins
from substrate.event import Event, ProducerRef
```

Old:

```python
def test_crc_splice_is_byte_identical_to_full_reencode():
    import rfc8785

    from substrate.encoding import to_canonical_builtins

    cases = [
        Event(
            seq=0,
            kind="substrate.RunStarted",
            schema="substrate.RunStarted@1",
            producer=None,
            t=1.0,
            payload={"a": 1, "z": [1, 2], "m": {"k": "v"}},
        ),
        Event(
            seq=7,
            kind="CountReached",
            schema="CountReached@1",
            producer=ProducerRef(kind="c", instance="01ABC", parent=None),
            t=1.5,
            payload={"n": 3},
        ),
        Event(seq=99, kind="X", schema="X@1", producer=None, t=0.0, payload={}),
        Event(
            seq=5,
            kind="Note",
            schema="Note@1",
            producer=None,
            t=2.0,
```

New:

```python
@pytest.mark.parametrize(
    "event",
    [
        Event(
            seq=0,
            kind="substrate.RunStarted",
            schema="substrate.RunStarted@1",
            producer=None,
            t=1.0,
            payload={"a": 1, "z": [1, 2], "m": {"k": "v"}},
        ),
        Event(
            seq=7,
            kind="CountReached",
            schema="CountReached@1",
            producer=ProducerRef(kind="c", instance="01ABC", parent=None),
            t=1.5,
            payload={"n": 3},
        ),
        Event(seq=99, kind="X", schema="X@1", producer=None, t=0.0, payload={}),
        Event(
            seq=5,
            kind="Note",
            schema="Note@1",
            producer=None,
            t=2.0,
```

Old:

```python
        ),
    ]
    for event in cases:
        line = framing.frame(event)
        b_disk = line[:-1]
        builtins = to_canonical_builtins(event)
        crc = b_disk[len(b'{"crc":"') :].split(b'"', 1)[0]
        full = rfc8785.dumps({**builtins, "crc": crc.decode()})
        assert b_disk == full, f"splice diverged from full re-encode for {event.kind}"
        assert framing.verify_line(b_disk)["seq"] == event.seq
```

New:

```python
        ),
    ],
    ids=lambda event: event.kind,
)
def test_crc_splice_is_byte_identical_to_full_reencode(event):
    line = framing.frame(event)[:-1]

    crc = line[len(b'{"crc":"') :].split(b'"', 1)[0]
    assert line == rfc8785.dumps({**to_canonical_builtins(event), "crc": crc.decode()})
    assert framing.verify_line(line)["seq"] == event.seq
```

**`test_read_first_envelope.py`**. Old:

```python
from substrate.runtime.execution import Runtime
from substrate.termination.policy import quiescence
```

New:

```python
from substrate.event.kinds import RUN_STARTED
from substrate.record.record_reader import read_first_envelope, read_record
from substrate.runtime.execution import Runtime
from substrate.termination.policy import quiescence
```

Old:

```python
    from substrate.event.kinds import RUN_STARTED
    from substrate.record.record_reader import read_first_envelope, read_record

    root = tmp_path / "run"
    await Runtime(root).run(_topo)
    first = read_first_envelope(root)
    assert first == next(iter(read_record(root)))
    assert first["kind"] == RUN_STARTED and first["seq"] == 0
    assert read_first_envelope(tmp_path / "missing") is None
```

New:

```python
    root = tmp_path / "run"
    await Runtime(root).run(_topo)

    first = read_first_envelope(root)

    assert first == next(iter(read_record(root)))
    assert first["kind"] == RUN_STARTED and first["seq"] == 0


def test_an_absent_record_has_no_first_envelope(tmp_path: Path) -> None:
    assert read_first_envelope(tmp_path / "missing") is None
```

### Content assertions

- `sh -c '! grep -nE "^    (import|from) |for event in cases" tests/record/test_framing.py tests/record/test_read_first_envelope.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/record/test_framing.py tests/record/test_read_first_envelope.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 tests/record/test_framing.py tests/record/test_read_first_envelope.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/record/test_framing.py tests/record/test_read_first_envelope.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/record/test_framing.py tests/record/test_read_first_envelope.py tests/test_structure.py` returns 0

## observation contract

None; the tests are the check.

## rules

- 21: one behavior in each test; a case that fails names itself.
- 9: imports at the top.

## done criteria

A frame that differs from its full encoding is named by the test that fails.

## notes

The second block ends inside the fourth event, whose payload between it and the third block does not change. It holds a line separator, U+2028, which an editor may show as a break; it is not touched.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
