# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the token counts of the Claude tokenizer on fixed texts, and the Claude factor."""

from __future__ import annotations

from substrate_language_models.token_count import CLAUDE_FACTOR, count_tokens
from substrate.testing_support.claude_token_texts import CODE, PROSE, SEED


def test_the_tokenizer_counts() -> None:
    assert count_tokens("hello world") == 2
    assert count_tokens("") == 0
    assert (count_tokens(CODE), count_tokens(PROSE), count_tokens(SEED)) == (440, 171, 800)
    assert CLAUDE_FACTOR == 1.5
