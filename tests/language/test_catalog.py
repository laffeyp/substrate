# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Kernel sprint 312: every profile measure has a catalog entry."""

from __future__ import annotations

import re

from substrate.language import profile
from substrate.language.catalog import CATALOG


def test_each_entry_is_complete() -> None:
    for m in CATALOG.values():
        assert m.short and m.unit and m.explanation, m.name
        assert m.low < m.high, m.name
        sentences = re.findall(r"[.!?](?:\s|$)", m.explanation)
        assert 1 <= len(sentences) <= 2, (m.name, m.explanation)


def test_each_profile_measure_is_catalogued() -> None:
    names = set(profile("Some text here.").measures)
    assert names <= set(CATALOG), sorted(names - set(CATALOG))
