# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Kernel sprint 312: the catalog names the session's relation measures, and the intent table reads
from the length and tone texts."""

from __future__ import annotations


from substrate.language import profile
from substrate.language.catalog import CATALOG
from substrate.session.vocabulary import (
    LANGUAGE_INTENTS,
    LENGTH_TEXTS,
    TONE_TEXTS,
    Control,
)


def test_the_catalog_names_exactly_the_profile_and_relation_measures() -> None:
    from substrate.language.catalog import Family
    from substrate.session.language_lines import relation_values

    relation = {m.name for m in CATALOG.values() if m.family is Family.RELATION}
    assert set(CATALOG) - relation == set(profile("One text. Two sentences.").measures)
    assert relation == set(relation_values("a question", "an answer")) | {"window_lsm"}


def test_every_intent_reads_from_a_control_text() -> None:
    for (control, position), intents in LANGUAGE_INTENTS.items():
        texts = LENGTH_TEXTS if control is Control.LENGTH else TONE_TEXTS
        assert position in texts, (control, position)
        for measure, _direction in intents:
            assert measure in CATALOG, measure
