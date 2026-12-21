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
