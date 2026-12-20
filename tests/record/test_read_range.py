# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests reading a seq range of a record without reading the whole record."""

from __future__ import annotations

import os
from pathlib import Path

import pytest

from substrate.event import Event
from substrate.exceptions import RecordGapError
from substrate.record import record_writer
from substrate.record.record_reader import read_range, read_record, sealed_segments
from substrate.record.record_writer import RecordWriter
from tests.record.opened_segments import keep_opened_segments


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
    monkeypatch.setattr(record_writer, "SEGMENT_MAX_BYTES", 600)
    rec = RecordWriter(root)
    for seq in range(n):
        rec.append(_note(seq, words=10))
    rec.close()


def test_a_range_returns_exactly_those_seqs(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = tmp_path / "rec"
    _write(root, 60, monkeypatch)
    assert len(sealed_segments(root)) >= 5
    got = list(read_range(root, 20, 33))
    assert [e["seq"] for e in got] == list(range(20, 34))
    full = {e["seq"]: e for e in read_record(root)}
    assert got == [full[s] for s in range(20, 34)]


def test_segments_before_the_range_are_not_read(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = tmp_path / "rec"
    _write(root, 60, monkeypatch)
    opened = keep_opened_segments(monkeypatch)

    list(read_range(root, 55, 59))

    names = [segment.name for segment in opened]
    sealed = [path.name for path in sealed_segments(root)]
    assert sealed[0] not in names, names
    assert len(names) < len(sealed), (names, sealed)


def test_a_range_past_the_end_raises(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    root = tmp_path / "rec"
    _write(root, 30, monkeypatch)
    with pytest.raises(RecordGapError):
        list(read_range(root, 25, 40))


def test_a_range_in_one_large_hot_segment_reads_from_the_end(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    root = tmp_path / "rec"
    rec = RecordWriter(root)
    for seq in range(20_000):
        rec.append(_note(seq, words=20))
    rec.close()
    assert sealed_segments(root) == []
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
    size = sum(f.stat().st_size for f in root.glob("events-*.jsonl"))
    assert sum(read) < size / 4, (sum(read), size)
