# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Wraps a Responder to cap its concurrent calls per key and retry when the provider is busy."""

from __future__ import annotations

import asyncio
from dataclasses import dataclass
from typing import TYPE_CHECKING

from .exceptions import ProviderRateLimited, ProviderRateLimitedError, ProviderStatusError

if TYPE_CHECKING:
    from .model_call import ModelRequest, ModelResponse, Responder


@dataclass(frozen=True)
class ProviderQuota:
    max_concurrent_per_model: int
    max_rpm: int | None = None
    max_tpm: int | None = None
    max_retries: int = 10


class OllamaQuota:
    @classmethod
    def free(cls) -> ProviderQuota:
        return ProviderQuota(max_concurrent_per_model=1)

    @classmethod
    def pro(cls) -> ProviderQuota:
        return ProviderQuota(max_concurrent_per_model=3)

    @classmethod
    def max_tier(cls) -> ProviderQuota:
        return ProviderQuota(max_concurrent_per_model=10)

    @classmethod
    def local(cls) -> ProviderQuota:
        return ProviderQuota(max_concurrent_per_model=16)


class SemaphorePool:
    def __init__(self) -> None:
        self._semaphores: dict[str, asyncio.Semaphore] = {}

    def semaphore_for(self, key: str, capacity: int) -> asyncio.Semaphore:
        if key not in self._semaphores:
            self._semaphores[key] = asyncio.Semaphore(capacity)
        return self._semaphores[key]


class RateLimitedResponder:
    def __init__(
        self,
        inner: Responder,
        *,
        key: str,
        quota: ProviderQuota,
        gates: SemaphorePool,
    ) -> None:
        self._inner = inner
        self._key = key
        self._quota = quota
        self._gates = gates

    @property
    def key(self) -> str:
        return self._key

    async def respond(self, request: ModelRequest) -> ModelResponse:
        sem = self._gates.semaphore_for(self._key, self._quota.max_concurrent_per_model)
        last_detail = ""
        for attempt in range(self._quota.max_retries):
            async with sem:
                try:
                    return await self._inner.respond(request)
                except ProviderStatusError as exc:
                    delay = (
                        exc.retry_after if exc.retry_after is not None else min(60.0, 2.0**attempt)
                    )
                    last_detail = f"HTTP {exc.status} attempt {attempt + 1}"
            await asyncio.sleep(delay)
        raise ProviderRateLimitedError(self._key, self._quota.max_retries, last_detail)


__all__ = [
    "OllamaQuota",
    "ProviderQuota",
    "ProviderRateLimited",
    "ProviderRateLimitedError",
    "RateLimitedResponder",
    "SemaphorePool",
]
