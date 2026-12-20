---
id: 331
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 331 — a test sees which segments of a record are opened

## scope

`tests/record/opened_segments.py` keeps the name and the flags of each record segment that is opened, by standing in for `os.open`. `tests/record/test_read_range.py` uses it in place of the private `_read_bytes_nofollow` of the reader.

## prerequisites

- none

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/record/test_read_range.py`
- `src/substrate/record/record_reader.py`

## signal contract

### Emits

- none; tests only

### Consumes

- the files under `context_files`

### Invariants

- `test_read_range.py` holds the same four tests, with every assertion they have.

## artifact contract

### Files created

- `tests/record/opened_segments.py`

### Files modified

- `tests/record/test_read_range.py`

### Edits

**`tests/record/opened_segments.py`**, the whole file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Keeps the name and the flags of each segment of a run record that is opened."""

from __future__ import annotations

import os
from pathlib import Path

import pytest


class OpenedSegment:
    def __init__(self, name: str, flags: int) -> None:
        self._name = name
        self._flags = flags

    @property
    def name(self) -> str:
        return self._name

    @property
    def flags(self) -> int:
        return self._flags


def keep_opened_segments(monkeypatch: pytest.MonkeyPatch) -> list[OpenedSegment]:
    opened: list[OpenedSegment] = []
    open_file = os.open

    def open_and_keep(
        path: str | bytes | os.PathLike[str],
        flags: int,
        mode: int = 0o777,
        *,
        dir_fd: int | None = None,
    ) -> int:
        name = Path(os.fsdecode(path)).name
        if name.startswith("events-"):
            opened.append(OpenedSegment(name, flags))
        return open_file(path, flags, mode, dir_fd=dir_fd)

    monkeypatch.setattr(os, "open", open_and_keep)
    return opened
```

**`tests/record/test_read_range.py`**. Old:

```python
from pathlib import Path
from typing import Any

import pytest

from substrate.event import Event
from substrate.record.record_reader import read_range
from substrate.exceptions import RecordGapError
from substrate.record import record_reader as reader_mod
from substrate.record import record_writer as record_mod
from substrate.record.record_reader import read_record, sealed_segments
from substrate.record.record_writer import RecordWriter
```

New:

```python
import os
from pathlib import Path

import pytest

from substrate.event import Event
from substrate.exceptions import RecordGapError
from substrate.record import record_writer
from substrate.record.record_reader import read_range, read_record, sealed_segments
from substrate.record.record_writer import RecordWriter
from tests.record.opened_segments import keep_opened_segments
```

Old:

```python
    monkeypatch.setattr(record_mod, "SEGMENT_MAX_BYTES", 600)
```

New:

```python
    monkeypatch.setattr(record_writer, "SEGMENT_MAX_BYTES", 600)
```

Old:

```python
    opened: list[str] = []
    real = reader_mod._read_bytes_nofollow

    def spy(path: Path) -> Any:
        opened.append(Path(path).name)
        return real(path)

    monkeypatch.setattr(reader_mod, "_read_bytes_nofollow", spy)
    list(read_range(root, 55, 59))
    sealed = [p.name for p in sealed_segments(root)]
    assert sealed[0] not in opened, opened
    assert len(opened) < len(sealed), (opened, sealed)
```

New:

```python
    opened = keep_opened_segments(monkeypatch)

    list(read_range(root, 55, 59))

    names = [segment.name for segment in opened]
    sealed = [path.name for path in sealed_segments(root)]
    assert sealed[0] not in names, names
    assert len(names) < len(sealed), (names, sealed)
```

Old:

```python
    read: list[int] = []
    real_read = reader_mod.os.read

    def counting_read(fd: int, n: int) -> bytes:
        data = real_read(fd, n)
        read.append(len(data))
        return data

    monkeypatch.setattr(reader_mod.os, "read", counting_read)
    got = list(read_range(root, 19_990, 19_999))
    monkeypatch.setattr(reader_mod.os, "read", real_read)
    assert [e["seq"] for e in got] == list(range(19_990, 20_000))
```

New:

```python
    read: list[int] = []
    read_file = os.read

    def read_and_count(fd: int, n: int) -> bytes:
        data = read_file(fd, n)
        read.append(len(data))
        return data

    with monkeypatch.context() as patched:
        patched.setattr(os, "read", read_and_count)
        got = list(read_range(root, 19_990, 19_999))

    assert [e["seq"] for e in got] == list(range(19_990, 20_000))
```

### Content assertions

Before these assertions and checks, run `uv run --locked --extra dev --python 3.12 ruff format tests/record/opened_segments.py tests/record/test_read_range.py`.

- `sh -c '! grep -n "reader_mod\|_read_bytes_nofollow" tests/record/test_read_range.py'`
- `grep -q "def keep_opened_segments" tests/record/opened_segments.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/record/opened_segments.py tests/record/test_read_range.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 tests/record/opened_segments.py tests/record/test_read_range.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/record/opened_segments.py tests/record/test_read_range.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/record/test_read_range.py tests/test_structure.py` returns 0

## observation contract

None; the tests are the check.

## rules

- 21: the test replaces the operating system's call, not a piece of the reader.
- 12: `pytest.MonkeyPatch` puts `os.open` back; `sealed_segments` lists the sealed files. Cards 332, 333 and 335 use the new helper.

## done criteria

The test of a range says which files were opened, whatever function opens them.

## notes

E5 correction, 2026-12-20: `OpenedSegment` has an explicit constructor and read-only name/flags properties. Its consumers use only those fields, not tuple operations. Every assertion and the operating-system observation boundary remain unchanged.

The old spy did not see the open segment, which the reader opens elsewhere. The new one does, and `len(names) < len(sealed)` still holds: the range is at the end of a record of more than five sealed segments.

The helper stands beside its users, as `frames.py` does. Only helpers that several folders share are in `tests/support/`.

`SEGMENT_MAX_BYTES` is a public constant of the writer; nothing else makes a small segment.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
