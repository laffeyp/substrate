# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The measures between a user's message and the reply."""

from __future__ import annotations

from typing import Final

from .measure import Family, Measure, measure_entry

_F = Family
RELATION_ENTRIES: Final[tuple[Measure, ...]] = (
    # the relation between a user's message and the reply (stream "turns")
    measure_entry(
        "length_ratio",
        "length ratio",
        "ratio",
        _F.RELATION,
        0,
        20,
        "Words in the reply for each word in the user's message.",
    ),
    measure_entry(
        "lexical_echo",
        "echo",
        "share",
        _F.RELATION,
        0,
        1,
        "The share of the user's own content words the reply uses. 1 means every one of them.",
    ),
    measure_entry(
        "phrase_copy_shared",
        "shared phrases",
        "phrases",
        _F.RELATION,
        0,
        20,
        "Four-word phrases the reply shares with the user's message.",
    ),
    measure_entry(
        "phrase_copy_share",
        "copied",
        "share",
        _F.RELATION,
        0,
        1,
        "The share of the reply's four-word phrases that also occur in the user's message.",
    ),
    measure_entry(
        "phrase_copy_longest_run",
        "longest copy",
        "words",
        _F.RELATION,
        0,
        20,
        "The longest run of words the reply copies from the user's message.",
    ),
    measure_entry(
        "ncd",
        "distance",
        "NCD",
        _F.RELATION,
        0,
        1.2,
        "How different the two texts look to a compressor (Cilibrasi and Vitányi 2005): near 0 alike, near 1 unrelated.",
    ),
    measure_entry(
        "lsm",
        "style match",
        "score",
        _F.RELATION,
        0,
        1,
        "How closely the reply's small words (pronouns, articles, prepositions) match the user's, from 0 to 1 (the categories of Ireland and colleagues, 2011). Needs 1,600 words on each side.",
    ),
    measure_entry(
        "window_lsm",
        "style match (window)",
        "score",
        _F.RELATION,
        0,
        1,
        "Style matching over the latest 3,200 words of each side, where one turn is too short to measure it.",
    ),
)
