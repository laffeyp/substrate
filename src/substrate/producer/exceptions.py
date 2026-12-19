# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The errors only the Producer that embeds an inner run raises."""

from __future__ import annotations

from ..exceptions import SubstrateError


class EmbeddedRunFailedError(SubstrateError):
    def __init__(self, message: str, *, inner_run_id: str, inner_root: str) -> None:
        super().__init__(message)
        self.inner_run_id = inner_run_id
        self.inner_root = inner_root


EmbeddedRunFailed = EmbeddedRunFailedError


class InnerRootRequiredError(SubstrateError, ValueError):
    pass


InnerRootRequired = InnerRootRequiredError


class EventCapExceededError(SubstrateError):
    def __init__(self, event_kind: str, limit: int | float, reason: str) -> None:
        super().__init__(f"{event_kind} over its cap of {limit}")
        self.event_kind = event_kind
        self.limit = limit
        self.reason = reason
