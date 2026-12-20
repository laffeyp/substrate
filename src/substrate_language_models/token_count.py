# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Counts the tokens of a text with the published Claude tokenizer stored beside this module."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Final

from tokenizers import Tokenizer

TOKENIZER_NAME: Final[str] = "claude-tokenizer"
CLAUDE_FACTOR: Final[float] = 1.50
_TOKENIZER_FILE: Final[Path] = Path(__file__).parent / "tokenizers" / "claude-tokenizer.json"


@lru_cache(maxsize=1)
def _tokenizer() -> Tokenizer:
    return Tokenizer.from_file(str(_TOKENIZER_FILE))


@lru_cache(maxsize=512)
def count_tokens(text: str) -> int:
    if not text:
        return 0
    return len(_tokenizer().encode(text, add_special_tokens=False).ids)


__all__ = ["CLAUDE_FACTOR", "TOKENIZER_NAME", "count_tokens"]
