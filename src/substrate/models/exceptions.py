# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The errors the language-model adapters raise."""

from __future__ import annotations


class IntrospectionUnavailable(Exception):
    pass


class ContextLengthUnknown(Exception):
    pass


class ProviderStatusError(RuntimeError):
    def __init__(self, status: int, retry_after: float | None, body: str) -> None:
        super().__init__(f"provider returned HTTP {status}: body={body!r}")
        self.status = status
        self.retry_after = retry_after
        self.body = body


class ProviderRateLimited(RuntimeError):
    def __init__(self, key: str, attempts: int, detail: str = "") -> None:
        super().__init__(f"provider rate-limited after {attempts} attempts on {key}: {detail}")
        self.key = key
        self.attempts = attempts
        self.detail = detail
