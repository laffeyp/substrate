# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests OllamaResponder.thinking and streamed_reply, the parts of its stream with no I/O."""

from __future__ import annotations

import pytest

from substrate_language_models.ollama.responder import OllamaResponder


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
