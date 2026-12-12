# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""What every profile measure is called, counted in and means.

One entry per measure `profile()` returns. The app reads this table (generated into
`web/vocabulary/language_measures.gen.ts`) for lane names, units, display ranges and the
two-sentence explanation every header and mark shows on hover. `Group` names the setting a measure
is meant to answer to; `Family` places the other measures for the full page.
"""

from __future__ import annotations

from typing import Final

from ..measures import MIN_WORDS_LSM
from .form import FORM_ENTRIES
from .lexicon import LEXICON_ENTRIES
from .measure import Family, Group, Measure
from .relation import RELATION_ENTRIES

__all__ = ["CATALOG", "LSM_MIN_WORDS", "RELATION_LANES", "Family", "Group", "Measure"]

CATALOG: Final[dict[str, Measure]] = {
    m.name: m for m in (*FORM_ENTRIES, *LEXICON_ENTRIES, *RELATION_ENTRIES)
}
# The relation measures the language page shows for the turns stream, in order.
RELATION_LANES: Final[tuple[str, ...]] = (
    "length_ratio",
    "lexical_echo",
    "phrase_copy_share",
    "phrase_copy_longest_run",
    "ncd",
    "window_lsm",
)
# The words each side's window needs before style match is measured (docs/language/windows-r2.md).
LSM_MIN_WORDS: Final[int] = MIN_WORDS_LSM
