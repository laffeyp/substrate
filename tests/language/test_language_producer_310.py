# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Kernel sprint 310: the `language` producer measures each turn between its final reply and
Returned (session vocabulary v0.11 § W). Written before the producer existed."""

from __future__ import annotations

import asyncio
import re
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest

from substrate.kernel.kinds import PRODUCER_FAILED, TRIGGER_FIRED
from substrate.kernel.log.record_reader import read_record
from substrate.kernel.runtime import Runtime
from substrate.session.language_lines import language_lines
from substrate.session import (
    LanguageDrift,
    LanguageProfile,
    ModelReply,
    Returned,
    UserMessage,
    session_topology,
)
from substrate.session import vocabulary as v
from substrate.testing import normalize
from substrate.testing import pin_frames
from substrate.agents.testing.responders import plain_respond_to
from tests.support.session_build import session_config

_FIXTURE_DIR = Path(__file__).resolve().parents[1] / "fixtures" / "characterization"


def _mask_instrument(value: Any) -> Any:
    if isinstance(value, dict):
        return {
            k: (
                "<instrument_sha256>"
                if k == "instrument_sha256"
                and isinstance(v, str)
                and re.fullmatch(r"[0-9a-f]{64}", v)
                else _mask_instrument(v)
            )
            for k, v in value.items()
        }
    if isinstance(value, list):
        return [_mask_instrument(v) for v in value]
    return value


class Scripted:
    """Answers from a function of the call count."""

    name = "scripted"
    respond = plain_respond_to

    def __init__(self, reply: Callable[[int], str]) -> None:
        self.reply, self.n = reply, 0

    def _reply(self, prompt: str) -> str:
        text = self.reply(self.n)
        self.n += 1
        return text


def _turn(root: Path, driver: Any, text: str, turn: int, *, language: bool = True) -> None:
    um = UserMessage(text=text, turn_index=turn, assembled_prompt="", slash_source="chat")
    topo = session_topology(
        config=session_config(
            driver=driver,
            driver_name="scripted",
            driver_context_tokens=100_000,
            seed="SEED",
            tools={},
            session_id="s_310",
            workspace_path=str(root.parent),
            first_turn_user_message=um if turn == 0 else None,
            language=language,
        )
    )
    rt = Runtime(root, persistent=True)
    asyncio.run(rt.run(topo, name="session") if turn == 0 else rt.resume(topo, resume_event=um))


def _events(root: Path) -> list[dict[str, Any]]:
    return list(read_record(root, resolve_blobs=True))


REPLIES = ["The service listens on port 8080. The config sets it.", "The host is localhost."]


def test_the_turn_is_measured_before_it_returns(tmp_path: Path) -> None:
    root = tmp_path / "record"
    driver = Scripted(lambda n: REPLIES[n])
    _turn(root, driver, "What port does it use?", 0)
    _turn(root, driver, "And the host?", 1)
    events = _events(root)
    for turn in (0, 1):
        reply = next(
            e
            for e in events
            if e["kind"] == ModelReply.__name__ and e["payload"]["turn_index"] == turn
        )
        returned = next(
            e
            for e in events
            if e["kind"] == Returned.__name__ and e["payload"]["turn_index"] == turn
        )
        between = [e for e in events if reply["seq"] < e["seq"] < returned["seq"]]
        profiles = [e["payload"] for e in between if e["kind"] == LanguageProfile.__name__]
        assert [(p["stream"], p["pairing"]) for p in profiles] == [
            ("user", None),
            ("model", None),
            ("relation", "final"),
            ("relation", "turn"),
        ]
        assert all(p["turn_index"] == turn for p in profiles)
    # The turn is returned by return-on-language alone: a return-on-reply firing beside it would race
    # the measurement, and the pause on Returned would cancel whatever was left of it.
    fired = [e["payload"]["trigger_id"] for e in events if e["kind"] == TRIGGER_FIRED]
    assert v.SessionTriggerId.RETURN_ON_REPLY not in fired
    assert fired.count(v.SessionTriggerId.RETURN_ON_LANGUAGE) == 2
    assert sum(1 for e in events if e["kind"] == Returned.__name__) == 2


def test_live_values_equal_the_command(tmp_path: Path) -> None:
    root = tmp_path / "record"
    driver = Scripted(lambda n: REPLIES[n])
    _turn(root, driver, "What port does it use?", 0)
    _turn(root, driver, "And the host?", 1)
    lines = list(language_lines(root))
    by_seq = {(x["seq"], x["stream"]): x for x in lines if x["stream"] in ("user", "model")}
    live = [e for e in _events(root) if e["kind"] == LanguageProfile.__name__]
    for e in live:
        p = e["payload"]
        if p["stream"] == "relation":
            line = next(
                x
                for x in lines
                if x["stream"] == "relation"
                and x["turn"] == p["turn_index"]
                and x["pairing"] == p["pairing"]
            )
            assert {k: line["values"][k] for k in p["measures"]} == p["measures"]
        else:
            line = by_seq[(p["source_seq"], p["stream"])]
            assert line["values"]["text"] == p["measures"]
        assert p["instrument_sha256"] == lines[0]["instrument_sha256"]


def test_language_off_records_no_language_event(tmp_path: Path) -> None:
    root = tmp_path / "record"
    _turn(root, Scripted(lambda n: REPLIES[n]), "What port does it use?", 0, language=False)
    kinds = {e["kind"] for e in _events(root)}
    assert LanguageProfile.__name__ not in kinds and Returned.__name__ in kinds


def test_a_failed_measurement_still_returns_the_turn(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import substrate.session.language_producer as lp

    def broken(*_: Any, **__: Any) -> Any:
        raise RuntimeError("measure failed")

    monkeypatch.setattr(lp, "profile", broken)
    root = tmp_path / "record"
    _turn(root, Scripted(lambda n: REPLIES[n]), "What port does it use?", 0)
    events = _events(root)
    failed = [e for e in events if e["kind"] == PRODUCER_FAILED]
    assert failed and "measure failed" in str(failed[0]["payload"])
    assert any(e["kind"] == Returned.__name__ for e in events)


def test_a_jump_in_reply_length_is_a_drift(tmp_path: Path) -> None:
    short = ["One two three four five.", "One two three four five six.", "One two three four."]
    long_reply = " ".join(["This reply is much longer than every reply before it."] * 6)
    root = tmp_path / "record"
    driver = Scripted(lambda n: short[n % 3] if n < 22 else long_reply)
    for turn in range(26):
        _turn(root, driver, f"Question {turn}?", turn)
    drifts = [e for e in _events(root) if e["kind"] == LanguageDrift.__name__]
    words = [
        e["payload"]
        for e in drifts
        if e["payload"]["measure"] == "words" and e["payload"]["stream"] == "model"
    ]
    assert words and words[0]["direction"] == "up"
    jump = next(
        e["seq"]
        for e in _events(root)
        if e["kind"] == ModelReply.__name__ and e["payload"]["turn_index"] == 22
    )
    assert words[0]["source_seq"] == jump


def test_language_frame_stream_is_pinned(tmp_path: Path) -> None:
    """Frame-level pin (sprint 361): the two-turn measured session's whole frame stream,
    LanguageProfile frames included, matches the committed fixture via 359's comparator. The
    tests above assert the profile ordering and values but not the whole frame stream; this pins
    it. The per-run noise is the absolute workspace path, normalized to `<WS>`, and the
    instrument hash, which names the host's zlib build and so differs by platform."""
    root = tmp_path / "record"
    driver = Scripted(lambda n: REPLIES[n])
    _turn(root, driver, "What port does it use?", 0)
    _turn(root, driver, "And the host?", 1)
    fresh = _mask_instrument(normalize(_events(root), workspace_paths=(str(tmp_path),)))
    diffs = pin_frames(fresh, _FIXTURE_DIR / "language_producer.frames.json")
    assert diffs == [], f"language frame stream diverged from the committed fixture: {diffs[:5]}"


def test_a_model_error_turn_is_not_measured(tmp_path: Path) -> None:
    def fail(n: int) -> str:
        raise RuntimeError("driver down")

    root = tmp_path / "record"
    _turn(root, Scripted(fail), "What port does it use?", 0)
    kinds = [e["kind"] for e in _events(root)]
    assert LanguageProfile.__name__ not in kinds and Returned.__name__ in kinds
