# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the record frame format, its CRC check and torn-tail recovery."""

import msgspec
import pytest
from hypothesis import given
from hypothesis import strategies as st

import substrate.record.framing as framing
from substrate.event import Event, ProducerRef
from substrate.exceptions import CRCMismatchError
from substrate.record.exceptions import FrameTooLargeError, TornFrameError


class _EventWithCrc(Event, frozen=True):
    crc: str


class _EventWithAlpha(Event, frozen=True):
    alpha: str


def _event(seq, payload=None):
    return Event(
        seq=seq,
        kind="K",
        schema="K@1",
        producer=None,
        t=0.0,
        payload=payload if payload is not None else {"n": seq},
    )


def test_frame_is_one_terminated_line_and_verifies():
    line = framing.frame(_event(1))
    assert line.endswith(b"\n") and line.count(b"\n") == 1
    fields = framing.verify_line(line[:-1])
    assert fields == msgspec.to_builtins(_event(1))
    assert "crc" not in fields


def test_frame_rejects_preexisting_crc():
    event = _EventWithCrc(
        seq=1, kind="K", schema="K@1", producer=None, t=0.0, payload={}, crc="deadbeef"
    )
    with pytest.raises(ValueError, match="WITHOUT a crc field"):
        framing.frame(event)


def test_frame_too_large(monkeypatch):
    monkeypatch.setattr(framing, "FRAME_MAX_BYTES", 32)
    with pytest.raises(FrameTooLargeError):
        framing.frame(_event(1, payload={"big": "x" * 100}))


def test_verify_detects_crc_corruption():
    line = framing.frame(_event(7))[:-1]
    corrupt = line.replace(b'"n":7', b'"n":8')
    with pytest.raises(CRCMismatchError):
        framing.verify_line(corrupt)


def test_verify_unparseable_is_torn():
    with pytest.raises(TornFrameError):
        framing.verify_line(b"{not json")


_PAYLOADS_WITHOUT_AN_ENCODING = {
    "a lone surrogate in a value": rb'"\ud800"',
    "a lone surrogate in a key": rb'{"\ud800":1}',
    "an integer out of range": b"9007199254740992",
    "a float out of range": b"1e999",
}


@pytest.mark.parametrize(
    "payload",
    _PAYLOADS_WITHOUT_AN_ENCODING.values(),
    ids=_PAYLOADS_WITHOUT_AN_ENCODING.keys(),
)
def test_verify_a_line_without_a_canonical_encoding_is_torn(payload):
    with pytest.raises(TornFrameError, match="no canonical encoding"):
        framing.verify_line(b'{"crc":"00000000","payload":' + payload + b"}")


def test_recover_names_the_line_without_a_canonical_encoding():
    first = framing.frame(_event(1))
    bad = rb'{"crc":"00000000","payload":"\ud800"}' + b"\n"

    with pytest.raises(CRCMismatchError, match="line 1"):
        framing.recover(first + bad + framing.frame(_event(3)))


def test_recover_keeps_whole_frames_and_cuts_torn_tail():
    good = framing.frame(_event(1)) + framing.frame(_event(2)) + framing.frame(_event(3))
    torn = good + b'{"seq":4,"kind":"K","sch'
    frames, cut = framing.recover(torn)
    assert [f["seq"] for f in frames] == [1, 2, 3]
    assert cut == len(good)


def test_recover_cuts_at_a_crc_mismatch_with_nothing_good_after_it():
    f1 = framing.frame(_event(1))
    bad = framing.frame(_event(2)).replace(b'"n":2', b'"n":9')
    frames, cut = framing.recover(f1 + bad)
    assert [f["seq"] for f in frames] == [1]
    assert cut == len(f1)


def test_recover_cuts_at_several_bad_lines_with_nothing_good_after_them():
    f1 = framing.frame(_event(1))
    bad = framing.frame(_event(2)).replace(b'"n":2', b'"n":9')
    frames, cut = framing.recover(f1 + bad + b"{not json\n" + b'{"seq":4,"ki')
    assert [f["seq"] for f in frames] == [1]
    assert cut == len(f1)


def test_recover_raises_for_a_crc_mismatch_with_a_good_line_after_it():
    f1 = framing.frame(_event(1))
    bad = framing.frame(_event(2)).replace(b'"n":2', b'"n":9')
    with pytest.raises(CRCMismatchError, match="line 1"):
        framing.recover(f1 + bad + framing.frame(_event(3)))


def test_recover_raises_for_an_unparseable_line_with_a_good_line_after_it():
    f1 = framing.frame(_event(1))
    with pytest.raises(CRCMismatchError, match="line 1"):
        framing.recover(f1 + b"{not json\n" + framing.frame(_event(3)))


@given(seqs=st.lists(st.integers(min_value=0, max_value=2**53 - 1), min_size=0, max_size=30))
def test_property_frame_then_recover_roundtrips(seqs):
    data = b"".join(framing.frame(_event(s)) for s in seqs)
    frames, cut = framing.recover(data)
    assert [f["seq"] for f in frames] == seqs
    assert cut == len(data)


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
            payload={
                "unicode": "café — naïve 日本語 😀",
                "quote": 'he said "hi"',
                "backslash": "a\\b\\c",
                "control": "tab\tnewline\nend",
                "u2028": "line sep para",
            },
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


def test_frame_fails_loud_if_a_key_sorts_before_crc():
    event = _EventWithAlpha(
        seq=0, kind="X", schema="X@1", producer=None, t=0.0, payload={}, alpha="sorts first"
    )
    with pytest.raises(ValueError, match="sort before 'crc'"):
        framing.frame(event)
