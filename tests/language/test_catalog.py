# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Kernel sprint 312: every profile measure has a catalog entry."""

from __future__ import annotations

import re

from substrate.language.catalog import CATALOG, RELATION_LANES, Group
from substrate.language.drift import WATCHED

GROUPS = {
    Group.LENGTH: {
        "words",
        "sentence_length_mean",
        "rate_padding_restatement_opening",
        "rate_padding_offer_of_more_closing",
    },
    Group.TONE: {
        "rate_hedges_hyland",
        "rate_boosters_hyland",
        "rate_contractions",
        "rate_liwc_positive_emotion",
        "format_exclamations",
    },
    Group.GUIDANCE: {
        "rate_kobak_style",
        "format_em_dashes",
        "format_bold_spans",
        "format_list_items",
    },
}


def test_the_watched_measures_carry_their_groups_and_no_other_does() -> None:
    assert set().union(*GROUPS.values()) == set(WATCHED)
    for group, names in GROUPS.items():
        assert {m.name for m in CATALOG.values() if m.group is group} == names


def test_each_entry_is_complete() -> None:
    for m in CATALOG.values():
        assert m.short and m.unit and m.explanation, m.name
        assert m.low < m.high, m.name
        sentences = re.findall(r"[.!?](?:\s|$)", m.explanation)
        assert 1 <= len(sentences) <= 2, (m.name, m.explanation)


def test_the_relation_lanes_are_catalogued() -> None:
    assert set(RELATION_LANES) <= set(CATALOG)
