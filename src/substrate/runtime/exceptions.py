# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The errors only the runtime raises."""

from __future__ import annotations

from ..exceptions import SubstrateError


class RecordNotAtRestError(SubstrateError, RuntimeError):
    pass


class _EventCapExceededError(SubstrateError):
    def __init__(self, event_kind: str, limit: int | float, reason: str) -> None:
        super().__init__(f"{event_kind} over its cap of {limit}")
        self.event_kind = event_kind
        self.limit = limit
        self.reason = reason
