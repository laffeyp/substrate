# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The language view pairs a reply with the latest UserMessage before it, as the `language` producer
does. Records written before the registry counted live messages carry a message whose turn_index is
one ahead of its replies; pairing by turn_index measured each reply against the next turn's message.
"""

from __future__ import annotations

from typing import Any

from substrate.session.language_lines import language_lines, relation_values


def _env(seq: int, kind: str, payload: dict[str, Any]) -> dict[str, Any]:
    return {"seq": seq, "t": float(seq), "kind": kind, "payload": payload}


def _message(seq: int, index: int, text: str) -> dict[str, Any]:
    return _env(seq, "UserMessage", {"text": text, "turn_index": index, "slash_source": "user"})


def _reply(seq: int, index: int, text: str) -> dict[str, Any]:
    payload = {"text": text, "stop_reason": "end_turn", "usage": {}, "turn_index": index, "step": 0}
    return _env(seq, "ModelReply", payload)


def test_a_reply_is_measured_against_the_message_that_started_its_turn() -> None:
    first = "Please read the parser module and tell me what it does."
    second = "Thanks."
    reply_one = "The parser module reads tokens and builds a tree of nodes from them in one pass."
    reply_two = "You are welcome."
    events = [
        _message(0, 1, first),  # one ahead of its replies, as the old registry numbered it
        _reply(1, 0, reply_one),
        _message(2, 2, second),
        _reply(3, 1, reply_two),
    ]
    finals = [
        line
        for line in language_lines(events)
        if line["stream"] == "relation" and line["pairing"] == "final"
    ]
    assert [line["seq"] for line in finals] == [1, 3]
    for line, (message, reply) in zip(finals, [(first, reply_one), (second, reply_two)]):
        want = relation_values(message, reply)
        assert line["values"]["length_ratio"] == want["length_ratio"]
