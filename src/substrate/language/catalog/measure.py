# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The types a measure description is written in, and the one function that builds an entry."""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
from typing import Final


class Group(StrEnum):
    """The setting a watched measure is meant to answer to; OTHER for the rest."""

    LENGTH = "length"
    TONE = "tone"
    GUIDANCE = "guidance"
    OTHER = "other"


class Family(StrEnum):
    """families, the order of the full page."""

    SIZE = "size and rhythm"
    DIVERSITY = "lexical diversity"
    FREQUENCY = "frequency structure"
    INFORMATION = "information"
    REPETITION = "repetition and burstiness"
    LONG_RANGE = "long-range structure"
    FORMAT = "format"
    READABILITY = "readability"
    LEXICON = "word lists"
    LIWC = "LIWC2007 categories"
    PADDING = "padding"
    RELATION = "the user's text and the reply"


@dataclass(frozen=True, slots=True)
class Measure:
    name: str  # the profile key
    short: str  # the lane header
    unit: str
    family: Family
    group: Group
    low: float  # the typical display range; a value past it draws to the edge
    high: float
    explanation: str  # two sentences at most
    # A count that grows with the text (words, sentences): a window's value is divided by the
    # texts in the window to read as a per-text average beside each text's own.
    count: bool = False


PER_K: Final = "per 1,000 words"


def measure_entry(
    name: str,
    short: str,
    unit: str,
    family: Family,
    low: float,
    high: float,
    explanation: str,
    group: Group = Group.OTHER,
) -> Measure:
    count = name in ("tokens", "words", "sentences", "paragraphs")
    return Measure(name, short, unit, family, group, low, high, explanation, count)
