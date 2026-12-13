# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""What every profile measure is called, counted in and means.

One entry per measure `profile()` returns: its name, short name, unit, display range and an
explanation of what is counted. `Family` places the measures for the full page.
"""

from __future__ import annotations

from typing import Final

from ..measures import MIN_WORDS_LSM
from .form import FORM_ENTRIES
from .lexicon import LEXICON_ENTRIES
from .measure import Family, Measure
from .relation import RELATION_ENTRIES

__all__ = ["CATALOG", "LSM_MIN_WORDS", "Family", "Measure"]

CATALOG: Final[dict[str, Measure]] = {
    m.name: m for m in (*FORM_ENTRIES, *LEXICON_ENTRIES, *RELATION_ENTRIES)
}
LSM_MIN_WORDS: Final[int] = MIN_WORDS_LSM
