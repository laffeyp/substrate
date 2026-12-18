# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The Bus part: the single writer every event of a run passes through."""

from .bus import Bus
from .exceptions import ReentrantAppendError

__all__ = ["Bus", "ReentrantAppendError"]
