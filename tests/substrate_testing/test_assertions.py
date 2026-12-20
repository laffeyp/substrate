# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the assertions over a record's events, and the pinning of frames to a fixture."""

import pytest

from substrate_testing.assertions import (
    assert_event,
    assert_no_event,
    assert_sequence,
    normalize,
    pin_frames,
)

_REGENERATE = "SUBSTRATE_REGENERATE_FIXTURES"


def _frame(seq, kind, **payload):
    return {"seq": seq, "kind": kind, "payload": payload}


_FRAMES = [_frame(0, "Note", text="tides", by="ada"), _frame(1, "Verdict", text="good")]


@pytest.fixture(autouse=True)
def no_fixture_is_written(monkeypatch):
    monkeypatch.delenv(_REGENERATE, raising=False)


def test_an_event_is_found_by_its_kind_and_a_part_of_its_payload():
    assert assert_event(_FRAMES, "Note", by="ada") == _FRAMES[0]


@pytest.mark.parametrize(("kind", "by"), [("Note", "bob"), ("Letter", "ada")])
def test_an_event_that_is_not_there_is_named(kind, by):
    with pytest.raises(AssertionError, match=f"no event kind='{kind}' with payload"):
        assert_event(_FRAMES, kind, by=by)


def test_the_absence_of_an_event_holds():
    assert_no_event(_FRAMES, "Note", by="bob")


def test_an_unexpected_event_is_named_with_its_seq():
    with pytest.raises(AssertionError, match="unexpected event kind='Verdict' at seq=1"):
        assert_no_event(_FRAMES, "Verdict")


def test_the_kinds_of_a_record_are_compared_in_order():
    assert assert_sequence(_FRAMES, ["Note", "Verdict"]) == _FRAMES
    with pytest.raises(AssertionError, match="sequence mismatch"):
        assert_sequence(_FRAMES, ["Verdict", "Note"])


def test_a_normalized_frame_has_no_path_and_no_time():
    frame = _frame(0, "Note", paths=["/work/a.py", {"at": "/work"}], wall_ms=12)

    (normalized,) = normalize([frame], workspace_paths=("", "/work"))

    assert normalized["payload"] == {"paths": ["<WS>/a.py", {"at": "<WS>"}]}


def test_frames_are_written_to_a_fixture_when_they_are_asked_for(tmp_path, monkeypatch):
    fixture = tmp_path / "pinned" / "frames.json"
    monkeypatch.setenv(_REGENERATE, "1")
    assert pin_frames(_FRAMES, fixture) == []
    monkeypatch.delenv(_REGENERATE)

    assert pin_frames(_FRAMES, fixture) == []
    (difference,) = pin_frames([_frame(0, "Note", text="rivers", by="ada"), _FRAMES[1]], fixture)
    assert (difference.value_a, difference.value_b) == ("rivers", "tides")


def test_frames_may_be_pinned_in_any_order(tmp_path, monkeypatch):
    fixture = tmp_path / "frames.json"
    monkeypatch.setenv(_REGENERATE, "1")
    pin_frames(_FRAMES, fixture)
    monkeypatch.delenv(_REGENERATE)

    assert pin_frames(_FRAMES[::-1], fixture, order_invariant=True) == []
    assert pin_frames(_FRAMES[::-1], fixture) != []


def test_a_fixture_that_is_not_there_says_how_to_make_it(tmp_path):
    with pytest.raises(AssertionError, match=f"regenerate with {_REGENERATE}=1"):
        pin_frames(_FRAMES, tmp_path / "none.json")
