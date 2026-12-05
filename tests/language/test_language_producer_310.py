# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Kernel sprint 310: the `language` producer measures each turn between its final reply and
Returned (session vocabulary v0.11 § W). Written before the producer existed."""

from __future__ import annotations

import asyncio
from collections.abc import Callable
from pathlib import Path
from typing import Any

import pytest

from substrate import api, app
from substrate.session import (
    LanguageDrift,
    LanguageProfile,
    ModelReply,
    Returned,
    UserMessage,
    session_topology,
)
from substrate.session import vocabulary as v
from substrate.session.language_producer import language_input, language_producer_factory
from tests._characterization_361 import normalize, pin_or_regen
from tests.support.plain_respond_to import plain_respond_to
from tests.support.session_build import session_config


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


def _turn(
    root: Path,
    driver: Any,
    text: str,
    turn: int,
    *,
    language: bool = True,
    slash_source: str = "chat",
) -> None:
    um = UserMessage(text=text, turn_index=turn, assembled_prompt="", slash_source=slash_source)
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
    rt = api.Runtime(root, persistent=True)
    asyncio.run(rt.run(topo, name="session") if turn == 0 else rt.resume(topo, resume_event=um))


def _events(root: Path) -> list[dict[str, Any]]:
    return list(api.read_record(root, resolve_blobs=True))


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
    fired = [e["payload"]["trigger_id"] for e in events if e["kind"] == api.TRIGGER_FIRED]
    assert v.SessionTriggerId.RETURN_ON_REPLY not in fired
    assert fired.count(v.SessionTriggerId.RETURN_ON_LANGUAGE) == 2
    assert sum(1 for e in events if e["kind"] == Returned.__name__) == 2


def test_live_values_equal_the_command(tmp_path: Path) -> None:
    root = tmp_path / "record"
    driver = Scripted(lambda n: REPLIES[n])
    _turn(root, driver, "What port does it use?", 0)
    _turn(root, driver, "And the host?", 1)
    lines = list(app.language_lines(root))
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


def _live_equals_lines(root: Path) -> list[dict[str, Any]]:
    """Every live profile's `window` and `window_lsm` keys against `language_lines` for the same
    text (session vocabulary § AJ): a measure the window leaves null is absent from `window`, and
    a delegate line has no window. Returns the live profile payloads."""
    lines = list(app.language_lines(root))
    by_seq = {
        (x["seq"], x["stream"]): x for x in lines if x["stream"] in ("user", "model", "delegate")
    }
    live = [e["payload"] for e in _events(root) if e["kind"] == LanguageProfile.__name__]
    for p in live:
        if p["stream"] == "relation":
            line = next(
                x
                for x in lines
                if x["stream"] == "relation"
                and x["turn"] == p["turn_index"]
                and x["pairing"] == p["pairing"]
            )
            assert p["window"] is None
            keys = {k for k in line["values"] if k.startswith("window_")}
            assert keys <= set(p["measures"])
            assert {k: p["measures"][k] for k in keys} == {k: line["values"][k] for k in keys}
            continue
        line = by_seq[(p["source_seq"], p["stream"])]
        expected = line["values"].get("window")
        if expected is None:
            assert p["stream"] == "delegate" and p["window"] is None
            continue
        assert p["window"] == {k: v for k, v in expected.items() if v is not None}
        assert p["window"]["window_words"] > 0 and p["window"]["window_texts"] > 0
    return live


def test_live_window_equals_language_lines(tmp_path: Path) -> None:
    root = tmp_path / "record"
    driver = Scripted(lambda n: REPLIES[n])
    _turn(root, driver, "What port does it use?", 0)
    _turn(root, driver, "And the host?", 1)
    live = _live_equals_lines(root)
    windowed = [p for p in live if p["stream"] in ("user", "model")]
    assert len(windowed) == 4 and all(p["window"] for p in windowed)
    # Under every measure's word minimum, the window's own null measures are left out, and the
    # style matching of two short windows is null with no category keys.
    assert all("window_lsm" in p["measures"] for p in live if p["stream"] == "relation")
    assert all(p["measures"]["window_lsm"] is None for p in live if p["stream"] == "relation")
    assert all("window_lsm_articles" not in p["measures"] for p in live)


def _prose(tag: str, n_words: int) -> str:
    """Distinct sentences of nine words each, `n_words` words or a little over."""
    sentences = [
        f"The {tag} section {i} says the system can use the cache and not the disk."
        for i in range(n_words // 14 + 1)
    ]
    return " ".join(sentences)


def test_live_window_with_long_texts_a_delegate_and_a_cut_window(tmp_path: Path) -> None:
    """Texts long enough that the trailing window is cut (WINDOW_WORDS 3,200) and the style
    matching is computed (MIN_WORDS_LSM 1,600); a delegate message is in neither window."""
    long_replies = [_prose(f"reply{n}", 1700) for n in range(4)]
    driver = Scripted(lambda n: long_replies[n])
    root = tmp_path / "record"
    _turn(root, driver, _prose("ask0", 1700), 0)
    _turn(root, driver, _prose("ask1", 1700), 1)
    _turn(root, driver, _prose("sub", 40), 2, slash_source="delegate")
    _turn(root, driver, _prose("ask3", 1700), 3)
    live = _live_equals_lines(root)
    by_stream = {
        s: [p for p in live if p["stream"] == s] for s in ("user", "model", "delegate", "relation")
    }
    assert [p["turn_index"] for p in by_stream["delegate"]] == [2]
    assert by_stream["delegate"][0]["window"] is None
    # The user window cut: by the last user message the oldest texts have left it.
    assert by_stream["user"][-1]["window"]["window_texts"] < 3
    # Style matching is computed for every relation profile once both windows hold 1,600 words.
    assert all(p["measures"]["window_lsm"] is not None for p in by_stream["relation"])
    assert all("window_lsm_articles" in p["measures"] for p in by_stream["relation"])
    # A text over its measure minimums leaves nothing null in `window`'s measures it has values for:
    # absent keys, never nulls.
    assert all(v is not None for p in live if p["window"] for v in p["window"].values())


def test_a_blobbed_prompt_composed_is_never_redeemed(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The producer reads the record raw and redeems only the kinds it reads: a long user message
    is read from the blob store, a long PromptComposed never is."""
    from substrate.kernel.log.blobstore import BlobStore

    root = tmp_path / "record"
    driver = Scripted(lambda n: REPLIES[n % 2])
    _turn(root, driver, "What port does it use?", 0)
    _turn(root, driver, "x " * 40_000 + " and the host?", 1)
    raw = list(api.read_record(root, resolve_blobs=False))
    composed = {
        x["payload"]["$blob"]
        for x in raw
        if x["kind"] == "PromptComposed" and "$blob" in x["payload"]
    }
    user_blobs = {
        x["payload"]["$blob"]
        for x in raw
        if x["kind"] == UserMessage.__name__ and "$blob" in x["payload"]
    }
    assert composed and user_blobs, "the record must hold both kinds of blob"
    # Run the producer body alone over turn 1, counting the blob reads it makes.
    fetched: list[str] = []
    real_get = BlobStore.get

    def counting_get(self: BlobStore, ref: Any) -> bytes:
        fetched.append(ref.sha256)
        return real_get(self, ref)

    monkeypatch.setattr(BlobStore, "get", counting_get)
    first = next(
        e["seq"]
        for e in raw
        if e["kind"] == UserMessage.__name__ and e["seq"] > 0 and _turn_of(e, root) == 1
    )
    last = max(e["seq"] for e in raw if e["kind"] == ModelReply.__name__)
    body = language_producer_factory(lambda: root)()

    async def run() -> list[Any]:
        return [x async for x in body(language_input(1, first, last))]

    out = asyncio.run(run())
    assert [type(x).__name__ for x in out][:4] == ["LanguageProfile"] * 4
    assert not composed & set(fetched), "a PromptComposed blob was redeemed"
    assert user_blobs <= set(fetched), "the long UserMessage was redeemed"


def _turn_of(envelope: dict[str, Any], root: Path) -> int:
    payload = api.resolve_blob_payload(envelope["payload"], root)
    return int(payload["turn_index"])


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
    failed = [e for e in events if e["kind"] == api.PRODUCER_FAILED]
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
    it. The only per-run noise is the absolute workspace path, normalized to `<WS>`."""
    root = tmp_path / "record"
    driver = Scripted(lambda n: REPLIES[n])
    _turn(root, driver, "What port does it use?", 0)
    _turn(root, driver, "And the host?", 1)
    fresh = normalize(_events(root), (str(tmp_path),))
    diffs = pin_or_regen(fresh, "language_producer.frames.json")
    assert diffs == [], f"language frame stream diverged from the committed fixture: {diffs[:5]}"


def test_a_model_error_turn_is_not_measured(tmp_path: Path) -> None:
    def fail(n: int) -> str:
        raise RuntimeError("driver down")

    root = tmp_path / "record"
    _turn(root, Scripted(fail), "What port does it use?", 0)
    kinds = [e["kind"] for e in _events(root)]
    assert LanguageProfile.__name__ not in kinds and Returned.__name__ in kinds
