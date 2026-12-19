# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the record writer: segment rolling, offloading, torn-tail recovery, and gaps on read."""

import pytest

import substrate.record.record_writer as record
from substrate.encoding import try_canonical
from substrate.event import Event
from substrate.exceptions import RecordGapError
from substrate.record.record_reader import (
    read_record,
    recover_open_segment,
    resolve_blob_payload,
)
from substrate.record.record_writer import BLOB_THRESHOLD_BYTES, Always, RecordWriter


def _event(seq):
    return Event(seq=seq, kind="K", schema="K@1", producer=None, t=float(seq), payload={"n": seq})


def test_write_then_read_roundtrip(tmp_path):
    w = RecordWriter(tmp_path, fsync=Always())
    for i in range(5):
        w.append(_event(i))
    w.close()
    got = list(read_record(tmp_path))
    assert [e["seq"] for e in got] == [0, 1, 2, 3, 4]
    assert (tmp_path / "events-000001.open.jsonl").exists()
    assert (tmp_path / "manifest.json").exists()


def test_segment_rolls_and_seals(tmp_path, monkeypatch):
    monkeypatch.setattr(record, "SEGMENT_MAX_BYTES", 150)
    w = RecordWriter(tmp_path, fsync=Always())
    for i in range(6):
        w.append(_event(i))
    w.close()
    sealed = sorted(
        p.name for p in tmp_path.glob("events-*.jsonl") if not p.name.endswith(".open.jsonl")
    )
    assert sealed, "expected at least one sealed segment after rolling"
    assert [e["seq"] for e in read_record(tmp_path)] == [0, 1, 2, 3, 4, 5]


def test_read_is_independent_of_manifest(tmp_path):
    w = RecordWriter(tmp_path, fsync=Always())
    for i in range(3):
        w.append(_event(i))
    w.close()
    (tmp_path / "manifest.json").unlink()
    assert [e["seq"] for e in read_record(tmp_path)] == [0, 1, 2]


def test_torn_tail_recovery_is_exact(tmp_path):
    w = RecordWriter(tmp_path, fsync=Always())
    for i in range(4):
        w.append(_event(i))
    w.close()
    hot = tmp_path / "events-000001.open.jsonl"
    with open(hot, "ab") as fh:
        fh.write(b'{"seq":4,"kind":"K","schema":"K@1","produc')
    kept = recover_open_segment(tmp_path)
    assert kept == 4
    assert [e["seq"] for e in read_record(tmp_path)] == [0, 1, 2, 3]
    assert hot.read_bytes().endswith(b"\n")


def _sealed(tmp_path):
    return sorted(p for p in tmp_path.glob("events-*.jsonl") if not p.name.endswith(".open.jsonl"))


def test_truncated_sealed_segment_is_detected(tmp_path, monkeypatch):
    monkeypatch.setattr(record, "SEGMENT_MAX_BYTES", 150)
    w = RecordWriter(tmp_path, fsync=Always())
    for i in range(6):
        w.append(_event(i))
    w.close()
    sealed = _sealed(tmp_path)
    assert sealed, "expected a sealed segment"
    sealed[0].write_bytes(sealed[0].read_bytes()[:-5])
    with pytest.raises(RecordGapError):
        list(read_record(tmp_path))


def test_lost_sealed_segment_is_detected(tmp_path, monkeypatch):
    monkeypatch.setattr(record, "SEGMENT_MAX_BYTES", 150)
    w = RecordWriter(tmp_path, fsync=Always())
    for i in range(8):
        w.append(_event(i))
    w.close()
    sealed = _sealed(tmp_path)
    assert len(sealed) >= 2, "expected multiple sealed segments"
    sealed[0].unlink()
    with pytest.raises(RecordGapError):
        list(read_record(tmp_path))


def _text_of_canonical_size(nbytes):
    return "x" * (nbytes - len('""'))


def test_a_value_at_the_threshold_is_not_offloaded(tmp_path):
    writer = RecordWriter(tmp_path)

    stub = writer.offload(try_canonical(_text_of_canonical_size(BLOB_THRESHOLD_BYTES)))
    writer.close()

    assert stub is None


def test_a_value_over_the_threshold_is_offloaded_and_its_stub_resolves(tmp_path):
    text = _text_of_canonical_size(BLOB_THRESHOLD_BYTES + 1)
    writer = RecordWriter(tmp_path)

    stub = writer.offload(try_canonical(text))
    writer.close()

    assert stub is not None
    assert stub["bytes"] == BLOB_THRESHOLD_BYTES + 1
    assert resolve_blob_payload(stub, tmp_path) == text
