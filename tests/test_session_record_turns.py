# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Characterization: `SessionRecord.turns()` is the one turn definition the old readers derived.

`session/record.py` gives the turn one type (`Turn`) and the reply rule one home (`is_final_reply`).
Three readers used to fold the turn themselves; two re-encoded the rule. This test pins the
equivalence that lets them derive instead:

1. **The turn's final reply reproduces `turn_replies`.** For every committed session record this
   repository ships, folding `.turns()` and taking each turn's `(final_reply_seq, final_reply_text)`
   equals `vocabulary.turn_replies` on the same events — the reader `turn_replies` now calls. If the
   fold grouped a reply into the wrong turn or dropped one, this fails naming the divergence.

2. **`Turn` carries the turn's `ModelThinking` frames and all its replies.** No committed record
   writes a `ModelThinking` event (its only appearance is the schema `$defs` a `RunStarted` carries),
   so the thinking fold and the multi-step `replies` list are driven over hand-built events of the
   documented shapes (session vocabulary § AI, § K.1).

3. **`Turn` is build-time only.** It names nothing on the wire, so it stays out of `SESSION_KINDS`
   (K266).

The test asserts the one definition reproduces the old readers; it does not weaken the comparison.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest

from substrate import api
from substrate.topologies.session import ModelReply, ModelThinking, UserMessage
from substrate.topologies.session.record import (
    SessionRecord,
    Turn,
    is_final_reply,
    turn_pairings,
)
from substrate.topologies.session.vocabulary import (
    SESSION_KINDS,
    LanguagePairing,
    StopReason,
    turn_replies,
)
from substrate.topologies.tool_loop import FinalAnswer

_REPO = Path(__file__).resolve().parents[1]
_COMMITTED_RECORDS: dict[str, Path] = {
    "parked_session": _REPO / "tests" / "golden" / "parked_session.record",
    "session_ci_mode": _REPO / "src/substrate/topologies/session/records/ci_mode.record",
    "daily_ci_mode": _REPO / "src/substrate/topologies/daily/records/ci_mode.record",
}


def _events(root: Path) -> list[dict[str, Any]]:
    assert root.exists(), f"committed record missing at {root}"
    envs = list(api.read_record(root, resolve_blobs=True))
    assert envs, f"committed record is empty at {root}"
    return envs


# ── 1. The turn's final reply reproduces turn_replies ────────────────────────────────────────────


@pytest.mark.parametrize("name", sorted(_COMMITTED_RECORDS))
def test_turns_final_reply_reproduces_turn_replies(name: str) -> None:
    events = _events(_COMMITTED_RECORDS[name])
    turns = SessionRecord.of(events).turns()
    derived = [
        (t.final_reply_seq, t.final_reply_text) for t in turns if t.final_reply_seq is not None
    ]
    assert derived == turn_replies(events)
    # Every record ships at least one replied turn, so the equivalence is exercised, not vacuous.
    assert derived, f"{name}: no turn reply found — the characterization would be vacuous"


def test_turns_carry_the_user_message_text_in_record_order(name: str = "session_ci_mode") -> None:
    events = _events(_COMMITTED_RECORDS[name])
    turns = SessionRecord.of(events).turns()
    user_texts = [
        str((e.get("payload") or {}).get("text", ""))
        for e in events
        if e.get("kind") == UserMessage.__name__
    ]
    assert [t.user_text for t in turns] == user_texts
    assert [t.index for t in turns] == [0, 1, 2]


# ── 2. Turn carries thinking frames and every reply of the turn ──────────────────────────────────


def _env(seq: int, kind: str, **payload: Any) -> dict[str, Any]:
    return {"seq": seq, "kind": kind, "payload": payload}


def test_turn_folds_thinking_and_keeps_every_step_reply() -> None:
    # A turn with two model steps: a tool-calling reply, the model's reasoning for the next step,
    # then the final reply. The documented shapes (ModelReply § K.1; ModelThinking § AI).
    events = [
        _env(1, UserMessage.__name__, text="do the thing", turn_index=0, slash_source=None),
        _env(
            2,
            ModelReply.__name__,
            text="calling a tool",
            stop_reason="tool_use",
            turn_index=0,
            step=0,
        ),
        _env(
            3,
            ModelThinking.__name__,
            chunk="the file is missing; answer plainly",
            turn_index=0,
            step=1,
        ),
        _env(
            4,
            ModelReply.__name__,
            text="here is the answer",
            stop_reason="end_turn",
            turn_index=0,
            step=1,
        ),
    ]
    (turn,) = SessionRecord.of(events).turns()

    # Every step's reply is kept, in order, with its stop reason — what turn_pairings reads.
    assert turn.replies == (
        (2, "calling a tool", "tool_use"),
        (4, "here is the answer", "end_turn"),
    )
    # The reasoning frame folded into the turn; no reply reader depends on it.
    assert turn.thinking == ("the file is missing; answer plainly",)
    # The final reply is the non-tool_use one — the rule turn_replies derives.
    assert (turn.final_reply_seq, turn.final_reply_text) == (4, "here is the answer")
    assert turn_replies(events) == [(4, "here is the answer")]

    # A split thinking output folds every chunk, in order.
    split = [
        _env(1, UserMessage.__name__, text="q", turn_index=0, slash_source=None),
        _env(
            2, ModelThinking.__name__, chunk="part one ", offset=0, eof=False, turn_index=0, step=0
        ),
        _env(3, ModelThinking.__name__, chunk="part two", offset=9, eof=True, turn_index=0, step=0),
        _env(4, ModelReply.__name__, text="a", stop_reason="end_turn", turn_index=0, step=0),
    ]
    (split_turn,) = SessionRecord.of(split).turns()
    assert split_turn.thinking == ("part one ", "part two")


def test_old_record_final_answer_is_the_turns_reply() -> None:
    # Before vocabulary v0.3 a turn's reply was a FinalAnswer; its ModelReply carried no stop_reason
    # and is not counted, so the reply is counted once (vocabulary § K.3).
    events = [
        _env(1, UserMessage.__name__, text="q", turn_index=0, slash_source=None),
        _env(
            2, ModelReply.__name__, text="thinking out loud", turn_index=0, step=0
        ),  # no stop_reason
        _env(3, FinalAnswer.__name__, text="the answer", steps=1),
    ]
    (turn,) = SessionRecord.of(events).turns()
    assert (turn.final_reply_seq, turn.final_reply_text) == (3, "the answer")
    assert turn_replies(events) == [(3, "the answer")]


def test_turn_pairings_reads_the_turns_replies() -> None:
    events = [
        _env(1, UserMessage.__name__, text="q", turn_index=0, slash_source=None),
        _env(
            2, ModelReply.__name__, text="step zero", stop_reason="tool_use", turn_index=0, step=0
        ),
        _env(
            3, ModelReply.__name__, text="final text", stop_reason="end_turn", turn_index=0, step=1
        ),
    ]
    (turn,) = SessionRecord.of(events).turns()
    assert turn.pairings == turn_pairings([(t, s) for _seq, t, s in turn.replies])
    assert turn.pairings == [
        (LanguagePairing.FINAL, "final text"),
        (LanguagePairing.TURN, "step zero\n\nfinal text"),
    ]


# ── 3. The reply rule and the build-time type ────────────────────────────────────────────────────


def test_is_final_reply_is_the_one_rule() -> None:
    assert is_final_reply(FinalAnswer.__name__, {})
    assert is_final_reply(ModelReply.__name__, {"stop_reason": "end_turn"})
    assert is_final_reply(ModelReply.__name__, {"stop_reason": StopReason.WRAP_UP})
    assert not is_final_reply(ModelReply.__name__, {"stop_reason": StopReason.TOOL_USE})
    assert not is_final_reply(ModelReply.__name__, {})  # a reply with no stop_reason is not counted
    assert not is_final_reply("SessionStarted", {})


def test_turn_is_build_time_only() -> None:
    assert Turn.__name__ not in SESSION_KINDS
    assert "Turn" not in SESSION_KINDS


# ── 4. SessionRecord is the kernel Record (sprint 462) ───────────────────────────────────────────


@pytest.mark.parametrize("name", sorted(_COMMITTED_RECORDS))
def test_session_record_of_a_path_gives_the_turns_the_resolved_iterable_gave(name: str) -> None:
    from substrate.kernel.record.read_model import Record

    root = _COMMITTED_RECORDS[name]
    from_path = SessionRecord.of(root)
    assert isinstance(from_path, Record)
    assert not hasattr(from_path, "_events")
    expected = SessionRecord.of(_events(root)).turns()
    assert from_path.turns() == expected
    # A Record already open is shared, not re-read: its frames are the SessionRecord's frames.
    shared = SessionRecord.of(Record.open(root))
    assert shared.turns() == expected
    assert [
        (t.final_reply_seq, t.final_reply_text) for t in expected if t.final_reply_seq is not None
    ] == (turn_replies(_events(root)))


def test_a_blob_stubbed_model_reply_reads_as_the_resolved_text(tmp_path: Path) -> None:
    import json

    from substrate.kernel.constants import BLOB_THRESHOLD_BYTES
    from substrate.kernel.record.blobstore import BlobStore

    big = "z" * (BLOB_THRESHOLD_BYTES + 1)
    payload = {"text": big, "stop_reason": StopReason.END_TURN}
    ref = BlobStore(tmp_path).put(json.dumps(payload).encode())
    stub = {"$blob": ref.sha256, "bytes": ref.bytes}
    frames = [
        _env(0, UserMessage.__name__, text="q", turn_index=0),
        _env(1, ModelReply.__name__, **payload),
    ]
    stubbed = [frames[0], {**frames[1], "payload": stub}]
    old = SessionRecord.of(frames).turns()  # the iterable-of-resolved-envelopes behaviour
    new = SessionRecord(tmp_path, stubbed).turns()  # a record with a store redeems the stub
    assert new == old
    assert new[0].final_reply_text == big
    # Envelopes handed in with no store stay as given (a stub is a stub), as the old iterable did.
    assert SessionRecord.of(stubbed).turns()[0].final_reply_text == ""
