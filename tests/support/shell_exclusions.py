# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The names a test's shell leaves out of its environment, as the suite's argument."""

from __future__ import annotations

from typing import Final

SHELL_EXCLUSIONS: Final[frozenset[str]] = frozenset(
    {"EXCLUDED_FROM_THE_SHELL", "ALSO_EXCLUDED_FROM_THE_SHELL"}
)
