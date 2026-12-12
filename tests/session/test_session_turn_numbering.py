# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""A UserMessage's turn_index is the session topology's own turn number.

The topology numbers a turn by the count of live UserMessages before it (`LiveUserTurns`); every
ModelReply, LanguageProfile and Returned of the turn carries that number. The registry numbered
the message instead from its own counter: the record's highest turn_index plus one, advanced after
every successful resume. Ending a session is a resume on `SessionEndRequested`, which appends no
UserMessage, so the counter skipped a number, and an ended session's next message carried an index
one ahead of its replies.
"""

from __future__ import annotations

from pathlib import Path

from substrate.kernel.log import framing
from substrate.kernel.log.record_reader import read_record
from substrate.agents.deterministic_responder import DeterministicResponder
from substrate.session import SessionEndRequested, UserMessage
from substrate.session import registry as sr
from substrate.session.vocabulary import CONTINUED_SLASH_SOURCE
from tests.support.registry_build import build_registry, run_turn


def _pairs(root: Path) -> list[tuple[int, int]]:
    """(the turn's UserMessage turn_index, a ModelReply turn_index) for every reply."""
    out: list[tuple[int, int]] = []
    message = None
    for env in read_record(root):
        if env["kind"] == UserMessage.__name__:
            message = int(env["payload"]["turn_index"])
        elif env["kind"] == "ModelReply" and message is not None:
            out.append((message, int(env["payload"]["turn_index"])))
    return out


def test_a_turn_after_the_session_ended_keeps_the_topologys_number(tmp_path: Path) -> None:
    reg = build_registry(tmp_path, DeterministicResponder(seed=0))
    sid = reg.create(
        session_id="s_0123456789abcdef",
        name=None,
        driver="deterministic",
        workspace=str(tmp_path / "ws"),
        workspace_shape="flat",
        bundle=None,
        seed="",
    ).session_id
    run_turn(reg, sid, "first")
    reg.turn_sync(sid, resume_event=SessionEndRequested(session_id=sid, source="test"))
    _, root = run_turn(reg, sid, "after the end")

    indexes = [e["payload"]["turn_index"] for e in read_record(root) if e["kind"] == "UserMessage"]
    assert indexes == [0, 1], f"turn indexes on the record: {indexes}"
    pairs = _pairs(root)
    assert pairs and all(m == r for m, r in pairs), f"(message, reply) turn indexes: {pairs}"


def test_the_record_scan_counts_live_messages(tmp_path: Path) -> None:
    """Imported messages are history; a record whose numbers already parted is numbered by count."""
    root = tmp_path / "record"
    root.mkdir()
    envelopes = [
        {
            "seq": seq,
            "kind": UserMessage.__name__,
            "payload": {"text": "q", "turn_index": index, "slash_source": source},
        }
        for seq, (index, source) in enumerate(
            [(-2, CONTINUED_SLASH_SOURCE), (-1, CONTINUED_SLASH_SOURCE), (0, "user"), (2, "user")]
        )
    ]
    (root / "events-000001.jsonl").write_bytes(b"".join(framing.frame(e) for e in envelopes))
    assert sr._next_turn_index_from_record(root) == 2
