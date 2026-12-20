---
id: 340
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 340 — the writer's tests write their records in one place

## scope

`tests/record/test_record_writer.py` writes its records through one function of its own, and lists sealed segments with the library's `sealed_segments`.

## prerequisites

- none

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/record/test_record_writer.py`

## signal contract

### Emits

- none; tests only

### Consumes

- the files under `context_files`

### Invariants

- The file holds the same eight tests, with every assertion.

## artifact contract

### Files created

- none

### Files modified

- `tests/record/test_record_writer.py`

### Edits

The whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the record writer: segment rolling, offloading, torn-tail recovery, and gaps on read."""

from pathlib import Path

import pytest

from substrate.encoding import try_canonical
from substrate.event import Event
from substrate.exceptions import RecordGapError
from substrate.record import record_writer
from substrate.record.record_reader import (
    read_record,
    recover_open_segment,
    resolve_blob_payload,
    sealed_segments,
)
from substrate.record.record_writer import BLOB_THRESHOLD_BYTES, Always, RecordWriter


def _write_events(root: Path, count: int) -> None:
    writer = RecordWriter(root, fsync=Always())
    for seq in range(count):
        writer.append(
            Event(seq=seq, kind="K", schema="K@1", producer=None, t=float(seq), payload={"n": seq})
        )
    writer.close()


def _recorded_seqs(root: Path) -> list[int]:
    return [envelope["seq"] for envelope in read_record(root)]


@pytest.fixture
def small_segments(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(record_writer, "SEGMENT_MAX_BYTES", 150)


def test_write_then_read_roundtrip(tmp_path: Path) -> None:
    _write_events(tmp_path, 5)

    assert _recorded_seqs(tmp_path) == [0, 1, 2, 3, 4]
    assert (tmp_path / "events-000001.open.jsonl").exists()
    assert (tmp_path / "manifest.json").exists()


@pytest.mark.usefixtures("small_segments")
def test_segment_rolls_and_seals(tmp_path: Path) -> None:
    _write_events(tmp_path, 6)

    assert sealed_segments(tmp_path), "expected at least one sealed segment after rolling"
    assert _recorded_seqs(tmp_path) == [0, 1, 2, 3, 4, 5]


def test_read_is_independent_of_manifest(tmp_path: Path) -> None:
    _write_events(tmp_path, 3)

    (tmp_path / "manifest.json").unlink()

    assert _recorded_seqs(tmp_path) == [0, 1, 2]


def test_torn_tail_recovery_is_exact(tmp_path: Path) -> None:
    _write_events(tmp_path, 4)
    hot = tmp_path / "events-000001.open.jsonl"
    with hot.open("ab") as segment:
        segment.write(b'{"seq":4,"kind":"K","schema":"K@1","produc')

    kept = recover_open_segment(tmp_path)

    assert kept == 4
    assert _recorded_seqs(tmp_path) == [0, 1, 2, 3]
    assert hot.read_bytes().endswith(b"\n")


@pytest.mark.usefixtures("small_segments")
def test_truncated_sealed_segment_is_detected(tmp_path: Path) -> None:
    _write_events(tmp_path, 6)
    sealed = sealed_segments(tmp_path)
    assert sealed, "expected a sealed segment"

    sealed[0].write_bytes(sealed[0].read_bytes()[:-5])

    with pytest.raises(RecordGapError):
        list(read_record(tmp_path))


@pytest.mark.usefixtures("small_segments")
def test_lost_sealed_segment_is_detected(tmp_path: Path) -> None:
    _write_events(tmp_path, 8)
    sealed = sealed_segments(tmp_path)
    assert len(sealed) >= 2, "expected multiple sealed segments"

    sealed[0].unlink()

    with pytest.raises(RecordGapError):
        list(read_record(tmp_path))


def _text_of_canonical_size(nbytes: int) -> str:
    return "x" * (nbytes - len('""'))


def test_a_value_at_the_threshold_is_not_offloaded(tmp_path: Path) -> None:
    writer = RecordWriter(tmp_path)

    stub = writer.offload(try_canonical(_text_of_canonical_size(BLOB_THRESHOLD_BYTES)))
    writer.close()

    assert stub is None


def test_a_value_over_the_threshold_is_offloaded_and_its_stub_resolves(tmp_path: Path) -> None:
    text = _text_of_canonical_size(BLOB_THRESHOLD_BYTES + 1)
    writer = RecordWriter(tmp_path)

    stub = writer.offload(try_canonical(text))
    writer.close()

    assert stub is not None
    assert stub["bytes"] == BLOB_THRESHOLD_BYTES + 1
    assert resolve_blob_payload(stub, tmp_path) == text
```

### Content assertions

- `sh -c 'test "$(grep -c "^def test_" tests/record/test_record_writer.py)" = 8'`
- `sh -c 'test "$(grep -c "fsync=Always" tests/record/test_record_writer.py)" = 1'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/record/test_record_writer.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 tests/record/test_record_writer.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/record/test_record_writer.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/record/test_record_writer.py tests/test_structure.py` returns 0

## observation contract

None; the tests are the check.

## rules

- 12: six copies of one loop are one function, and two copies of `sealed_segments` are gone.
- 21: each test reads as setup, action, result.

## done criteria

How the tests write a record is said once in the file.

## notes

`test_damage_inside_a_record.py` and `test_read_range.py` write records of other shapes for other reasons, each through one function of its own.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
