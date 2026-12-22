# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that a bad line before a good one is damage that readers report, not a torn tail to cut."""

from __future__ import annotations

from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest
from msgspec import Struct

import substrate.record.record_writer as record_writer
from substrate.event import Event
from substrate.exceptions import CRCMismatchError
from substrate.record.exceptions import SegmentDamagedError
from substrate.producer.input_producer import input_producer
from substrate.topology.at_rest import append_input
from substrate.record import framing
from substrate.record.live import LiveRecord
from substrate.record.locking import acquire_lock, release_lock
from substrate.record.record_reader import (
    read_record,
    recover_and_read,
    recover_open_segment,
    sealed_segments,
)
from substrate.record.record_writer import Always, RecordWriter
from substrate.topology.runtime import Runtime
from substrate.topology.topology import Initial
from tests.support.pause_resume import ApprovalGranted, approver, pause_resume_topology

HOT_NAME = "events-000001.open.jsonl"
WHERE = ("first", "middle", "last_but_one")


class Note(Struct, frozen=True):
    text: str


_NOTE = input_producer(Note)


def _event(seq: int) -> Event:
    return Event(seq=seq, kind="K", schema="K@1", producer=None, t=float(seq), payload={"n": seq})


def _line_of(where: str, count: int) -> int:
    return {"first": 0, "middle": count // 2, "last_but_one": count - 2}[where]


def _flip_a_byte(path: Path, index: int) -> None:
    lines = path.read_bytes().split(b"\n")
    damaged = bytearray(lines[index])
    damaged[len(damaged) // 2] ^= 1
    lines[index] = bytes(damaged)
    path.write_bytes(b"\n".join(lines))


async def _paused_record(root: Path) -> tuple[Path, int]:
    result = await Runtime(root, persistent=True).run(pause_resume_topology)
    assert result.status == "paused"
    hot = root / HOT_NAME
    return hot, hot.read_bytes().count(b"\n")


def _written(root: Path, count: int) -> None:
    writer = RecordWriter(root, fsync=Always())
    for seq in range(count):
        writer.append(_event(seq))
    writer.close()


@pytest.mark.parametrize("where", WHERE)
async def test_read_record_raises_for_damage_and_names_the_line_and_seq(
    tmp_path: Path, where: str
) -> None:
    hot, count = await _paused_record(tmp_path / "rec")
    index = _line_of(where, count)
    _flip_a_byte(hot, index)
    with pytest.raises(CRCMismatchError) as raised:
        list(read_record(tmp_path / "rec"))
    assert HOT_NAME in str(raised.value)
    assert f"line {index}" in str(raised.value)
    assert f"expected seq {index}" in str(raised.value)


@pytest.mark.parametrize("where", WHERE)
async def test_recovery_raises_for_damage_and_leaves_the_file_whole(
    tmp_path: Path, where: str
) -> None:
    hot, count = await _paused_record(tmp_path / "rec")
    _flip_a_byte(hot, _line_of(where, count))
    before = hot.read_bytes()
    with pytest.raises(CRCMismatchError):
        recover_open_segment(tmp_path / "rec")
    with pytest.raises(CRCMismatchError):
        recover_and_read(tmp_path / "rec")
    assert hot.read_bytes() == before


@pytest.mark.parametrize("where", WHERE)
async def test_a_resume_is_refused_for_damage_and_frees_the_lock(
    tmp_path: Path, where: str
) -> None:
    hot, count = await _paused_record(tmp_path / "rec")
    _flip_a_byte(hot, _line_of(where, count))
    before = hot.read_bytes()
    with pytest.raises(CRCMismatchError):
        await Runtime(tmp_path / "rec", persistent=True).resume_with(
            pause_resume_topology,
            Initial(approver, ApprovalGranted(approved=True)),
        )
    assert hot.read_bytes() == before
    release_lock(acquire_lock(tmp_path / "rec", start_time=0.0))


@pytest.mark.parametrize("where", WHERE)
async def test_an_event_appended_at_rest_is_refused_for_damage(tmp_path: Path, where: str) -> None:
    hot, count = await _paused_record(tmp_path / "rec")
    _flip_a_byte(hot, _line_of(where, count))
    before = hot.read_bytes()
    with pytest.raises(CRCMismatchError):
        append_input(tmp_path / "rec", Initial(_NOTE, Note(text="saved")))
    assert hot.read_bytes() == before
    release_lock(acquire_lock(tmp_path / "rec", start_time=0.0))


async def test_a_torn_tail_is_cut_at_the_same_byte(tmp_path: Path) -> None:
    hot, count = await _paused_record(tmp_path / "rec")
    whole = hot.read_bytes()
    hot.write_bytes(whole + b'{"crc":"0000","kind"')
    assert recover_open_segment(tmp_path / "rec") == count
    assert hot.read_bytes() == whole


async def test_a_damaged_last_line_with_nothing_after_it_is_cut_as_before(tmp_path: Path) -> None:
    hot, count = await _paused_record(tmp_path / "rec")
    whole = hot.read_bytes()
    _flip_a_byte(hot, count - 1)
    assert recover_open_segment(tmp_path / "rec") == count - 1
    assert hot.read_bytes() == whole[: whole.rindex(b"\n", 0, len(whole) - 1) + 1]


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
    first_hot_seq = sum(p.read_bytes().count(b"\n") for p in sealed)
    hot = next(tmp_path.glob("events-*.open.jsonl"))
    assert hot.read_bytes().count(b"\n") >= 2
    _flip_a_byte(hot, 0)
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


def test_a_torn_tail_verifies_each_whole_line_once(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _written(tmp_path, 12)
    hot = next(tmp_path.glob("events-*.open.jsonl"))
    hot.write_bytes(hot.read_bytes() + b'{"crc":"00')
    verified = _keep_verified_lines(monkeypatch)

    assert len(list(read_record(tmp_path))) == 12
    assert len(verified) == 12


def test_a_follower_gives_what_stands_before_the_damage_and_says_so(tmp_path: Path) -> None:
    _written(tmp_path, 10)
    hot = next(tmp_path.glob("events-*.open.jsonl"))
    _flip_a_byte(hot, 6)
    follower = LiveRecord(tmp_path, poll_ms=1)
    assert [e["seq"] for e in follower.read_new()] == [0, 1, 2, 3, 4, 5]
    assert follower.damage is not None
    assert "line 6" in follower.damage and "expected seq 6" in follower.damage
    assert follower.read_new() == []


def test_a_follower_does_not_call_a_line_being_written_damage(tmp_path: Path) -> None:
    _written(tmp_path, 4)
    hot = next(tmp_path.glob("events-*.open.jsonl"))
    unfinished = framing.frame(_event(4))[:-9]
    hot.write_bytes(hot.read_bytes() + unfinished)
    follower = LiveRecord(tmp_path, poll_ms=1)
    assert [e["seq"] for e in follower.read_new()] == [0, 1, 2, 3]
    assert follower.damage is None
    hot.write_bytes(hot.read_bytes()[: -len(unfinished)] + framing.frame(_event(4)))
    assert [e["seq"] for e in follower.read_new()] == [4]
    assert follower.damage is None


def test_a_bad_last_line_is_damage_only_once_a_good_line_follows_it(tmp_path: Path) -> None:
    _written(tmp_path, 5)
    hot = next(tmp_path.glob("events-*.open.jsonl"))
    _flip_a_byte(hot, 4)
    follower = LiveRecord(tmp_path, poll_ms=1)
    assert [e["seq"] for e in follower.read_new()] == [0, 1, 2, 3]
    assert follower.damage is None
    hot.write_bytes(hot.read_bytes() + framing.frame(_event(5)))
    assert follower.read_new() == []
    assert follower.damage is not None and "line 4" in follower.damage


async def test_the_error_carries_the_segment_the_line_and_the_seq(tmp_path: Path) -> None:
    hot, count = await _paused_record(tmp_path / "rec")
    index = _line_of("middle", count)
    _flip_a_byte(hot, index)
    with pytest.raises(SegmentDamagedError) as raised:
        list(read_record(tmp_path / "rec"))
    assert (raised.value.segment, raised.value.line, raised.value.expected_seq) == (
        HOT_NAME,
        index,
        index,
    )


def _rolled(root: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    line_bytes = len(framing.frame(_event(0)))
    monkeypatch.setattr(record_writer, "SEGMENT_MAX_BYTES", line_bytes * 5 - 1)
    _written(root, 8)
    sealed = sealed_segments(root)
    assert [path.read_bytes().count(b"\n") for path in sealed] == [5]
    return sealed[0]


@pytest.mark.parametrize("line", [0, 2, 4])
def test_a_follower_stops_at_damage_in_a_sealed_segment_and_keeps_saying_so(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, line: int
) -> None:
    sealed = _rolled(tmp_path, monkeypatch)
    _flip_a_byte(sealed, line)
    follower = LiveRecord(tmp_path, poll_ms=1)
    assert [e["seq"] for e in follower.read_new()] == list(range(line))
    first = follower.damage
    assert first is not None
    assert sealed.name in first and f"line {line}" in first and f"expected seq {line}" in first
    assert follower.read_new() == []
    assert follower.damage == first


def test_a_follower_reads_a_whole_rolled_record_without_damage(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _rolled(tmp_path, monkeypatch)
    follower = LiveRecord(tmp_path, poll_ms=1)
    assert [e["seq"] for e in follower.read_new()] == list(range(8))
    assert follower.damage is None
