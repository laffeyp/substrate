# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The error only the Bus raises."""

from __future__ import annotations

from ..exceptions import SubstrateError


class ReentrantAppendError(SubstrateError):
    pass
