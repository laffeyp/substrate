# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The pure members of OllamaResponder's streaming read (sprint 554a).

`thinking` and `streamed_reply` are the no-I/O halves of the 554a streaming
addition: the public read of the `think` flag, and the assembly of a streamed
reply's accumulated `content` with its final NDJSON line. The network path —
`astream_chat` against a live daemon — is covered by the session test in 554b.
"""

from __future__ import annotations

import pytest

from substrate.agents.ollama.responder import OllamaResponder


def test_thinking_reads_the_think_flag() -> None:
    assert OllamaResponder("m", think=True).thinking is True
    assert OllamaResponder("m").thinking is False


def test_streamed_reply_assembles_text_and_usage() -> None:
    r = OllamaResponder("m").streamed_reply(
        "abc", {"done_reason": "stop", "eval_count": 7, "prompt_eval_count": 3}
    )
    assert r.text == "abc"
    assert r.usage.completion_tokens == 7
    assert r.usage.prompt_tokens == 3
    assert r.usage.estimated is False


def test_streamed_reply_refuses_a_length_cut() -> None:
    with pytest.raises(RuntimeError):
        OllamaResponder("m").streamed_reply(
            "x", {"done_reason": "length", "eval_count": 1, "prompt_eval_count": 1}
        )
