---
id: 337
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 337 — damage and a full disk come from outside the library

## scope

`test_record_integrity.py` makes an append fail by an `os.write` that finds no space, not by replacing `RecordWriter.append`. `test_damage_inside_a_record.py` imports nothing from another test, counts verified lines in one helper, and tests each reader by itself.

## prerequisites

- none

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/record/test_record_integrity.py`
- `tests/record/test_damage_inside_a_record.py`
- `src/substrate/record/record_writer.py`, lines 118–127
- `src/substrate/bus/open_bus.py`, lines 170–205

## signal contract

### Emits

- none; tests only

### Consumes

- the files under `context_files`

### Invariants

- No assertion goes.

## artifact contract

### Files created

- none

### Files modified

- `tests/record/test_record_integrity.py`
- `tests/record/test_damage_inside_a_record.py`

### Edits

**`test_record_integrity.py`**. Old:

```python
import json
from collections.abc import AsyncIterator
from pathlib import Path
```

New:

```python
import errno
import json
import os
from collections.abc import AsyncIterator
from pathlib import Path
```

Old:

```python
from substrate.record.exceptions import FrameTooLargeError
from substrate.record.record_reader import read_record
```

New:

```python
from substrate.record.record_reader import read_record
```

Old:

```python
async def _note(inp: object) -> AsyncIterator[Note]:
    text = inp.get("text", "x") if hasattr(inp, "get") else "x"  # type: ignore[union-attr]
    yield Note(text=text)
```

New:

```python
async def _note(given: dict[str, str]) -> AsyncIterator[Note]:
    yield Note(text=given["text"])
```

Old:

```python
    from substrate.record.record_writer import RecordWriter

    real_append = RecordWriter.append
    state = {"failed": False}

    def append_once_fails(self: RecordWriter, event: Event) -> None:
        if event.kind == "Note" and not state["failed"]:
            state["failed"] = True
            raise FrameTooLargeError("planted")
        real_append(self, event)

    monkeypatch.setattr(RecordWriter, "append", append_once_fails)
    root = tmp_path / "run"
    await Runtime(root, persistent=True).run(_paused_topology)
    seqs = [int(e["seq"]) for e in read_record(root)]
    assert seqs == list(range(len(seqs))), f"a gap in {seqs}"
```

New:

```python
    write = os.write
    refused: list[bytes] = []

    def refuse_the_first_note(fd: int, data: bytes) -> int:
        if b'"kind":"Note"' in data and not refused:
            refused.append(data)
            raise OSError(errno.ENOSPC, os.strerror(errno.ENOSPC))
        return write(fd, data)

    monkeypatch.setattr(os, "write", refuse_the_first_note)
    root = tmp_path / "run"

    await Runtime(root, persistent=True).run(_paused_topology)

    seqs = [int(e["seq"]) for e in read_record(root)]
    assert len(refused) == 1
    assert seqs == list(range(len(seqs))), f"a gap in {seqs}"
```

**`test_damage_inside_a_record.py`**. Old:

```python
from pathlib import Path
from typing import Any

import pytest

import substrate.record.record_writer as record_writer
```

New:

```python
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest
from msgspec import Struct

import substrate.record.record_writer as record_writer
```

Old:

```python
from substrate.record.record_reader import (
    read_record,
    recover_and_read,
    recover_open_segment,
)
from substrate.record.record_writer import Always, RecordWriter
from substrate.runtime.execution import Runtime
from tests.runtime.test_append_at_rest import Note
from tests.support.pause_resume import ApprovalGranted, pause_resume_topology

HOT_NAME = "events-000001.open.jsonl"
WHERE = ("first", "middle", "last_but_one")
```

New:

```python
from substrate.record.record_reader import (
    read_record,
    recover_and_read,
    recover_open_segment,
    sealed_segments,
)
from substrate.record.record_writer import Always, RecordWriter
from substrate.runtime.execution import Runtime
from tests.support.pause_resume import ApprovalGranted, pause_resume_topology

HOT_NAME = "events-000001.open.jsonl"
WHERE = ("first", "middle", "last_but_one")


class Note(Struct, frozen=True):
    text: str
```

Old:

```python
def test_damage_in_the_open_segment_after_sealed_ones_expects_the_next_seq(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(record_writer, "SEGMENT_MAX_BYTES", 250)
    _written(tmp_path, 8)
    sealed = sorted(p for p in tmp_path.glob("events-*.jsonl") if ".open." not in p.name)
    assert sealed, "no segment rolled"
```

New:

```python
@pytest.mark.parametrize(
    "read",
    [lambda root: list(read_record(root)), recover_open_segment],
    ids=["read_record", "recover_open_segment"],
)
def test_damage_in_the_open_segment_after_sealed_ones_expects_the_next_seq(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, read: Callable[[Path], object]
) -> None:
    monkeypatch.setattr(record_writer, "SEGMENT_MAX_BYTES", 250)
    _written(tmp_path, 8)
    sealed = sealed_segments(tmp_path)
    assert sealed, "no segment rolled"
```

Old:

```python
    before = hot.read_bytes()
    for reading in (lambda: list(read_record(tmp_path)), lambda: recover_open_segment(tmp_path)):
        with pytest.raises(CRCMismatchError) as raised:
            reading()
        assert hot.name in str(raised.value)
        assert "line 0" in str(raised.value)
        assert f"expected seq {first_hot_seq}" in str(raised.value)
    assert hot.read_bytes() == before


def test_a_clean_record_verifies_each_line_once(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _written(tmp_path, 12)
    calls: list[bytes] = []
    real = framing.verify_line

    def counting(line: bytes) -> dict[str, Any]:
        calls.append(line)
        return real(line)

    monkeypatch.setattr(framing, "verify_line", counting)
    assert len(list(read_record(tmp_path))) == 12
    assert len(calls) == 12
```

New:

```python
    before = hot.read_bytes()

    with pytest.raises(CRCMismatchError) as raised:
        read(tmp_path)

    assert hot.name in str(raised.value)
    assert "line 0" in str(raised.value)
    assert f"expected seq {first_hot_seq}" in str(raised.value)
    assert hot.read_bytes() == before


def _keep_verified_lines(monkeypatch: pytest.MonkeyPatch) -> list[bytes]:
    verified: list[bytes] = []
    verify_line = framing.verify_line

    def verify_and_keep(line: bytes) -> dict[str, Any]:
        verified.append(line)
        return verify_line(line)

    monkeypatch.setattr(framing, "verify_line", verify_and_keep)
    return verified


def test_a_clean_record_verifies_each_line_once(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _written(tmp_path, 12)
    verified = _keep_verified_lines(monkeypatch)

    assert len(list(read_record(tmp_path))) == 12
    assert len(verified) == 12
```

Old:

```python
    hot.write_bytes(hot.read_bytes() + b'{"crc":"00')
    calls: list[bytes] = []
    real = framing.verify_line

    def counting(line: bytes) -> dict[str, Any]:
        calls.append(line)
        return real(line)

    monkeypatch.setattr(framing, "verify_line", counting)
    assert len(list(read_record(tmp_path))) == 12
    assert len(calls) == 12
```

New:

```python
    hot.write_bytes(hot.read_bytes() + b'{"crc":"00')
    verified = _keep_verified_lines(monkeypatch)

    assert len(list(read_record(tmp_path))) == 12
    assert len(verified) == 12
```

Old:

```python
    sealed = [p for p in sorted(root.glob("events-*.jsonl")) if ".open." not in p.name]
    assert [path.read_bytes().count(b"\n") for path in sealed] == [5]
```

New:

```python
    sealed = sealed_segments(root)
    assert [path.read_bytes().count(b"\n") for path in sealed] == [5]
```

### Content assertions

- `sh -c '! grep -n "tests.runtime\|def counting" tests/record/test_damage_inside_a_record.py'`
- `sh -c '! grep -n "RecordWriter\|^    from \|type: ignore" tests/record/test_record_integrity.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/record/test_record_integrity.py tests/record/test_damage_inside_a_record.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 tests/record/test_record_integrity.py tests/record/test_damage_inside_a_record.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/record/test_record_integrity.py tests/record/test_damage_inside_a_record.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/record/test_record_integrity.py tests/record/test_damage_inside_a_record.py tests/test_structure.py` returns 0

## observation contract

None; the tests are the check.

## rules

- 21: the test replaces the disk, not the writer; one behavior in each test.
- 12: `sealed_segments` of the library; one helper for what two tests counted.

## done criteria

A failed append is made by the operating system, and neither file reads another test.

## notes

- The write that fails raises before the writer or the Bus counts the event, as the planted error did. The run ends as failed, and its `RunFinalised` takes the seq the event would have had.
- Every input of `_note` has a `text`, so the default it fell back on was never used.
- `_keep_verified_lines` stands in for `framing.verify_line`, a public function of the library. How often a line is verified is the whole of what the two tests ask, and nothing outside the library shows it. They stay as they are. No code of ruff's sees them, so they need no ignore.
- `Note` is three lines, and each file that records one declares its own, as the other tests of the folder do.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
