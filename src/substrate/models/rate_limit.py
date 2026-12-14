# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Provider-agnostic rate-limit wrapper for Responders (design DESIGN-2026-08-11).

Every LLM provider has capacity limits — Ollama Cloud caps concurrent MODELS per
tier (Free 1, Pro 3, Max 10), OpenAI + Anthropic cap requests-per-minute and
tokens-per-minute per tier, xAI + Gemini have their own shapes. The naive posture
(fire N concurrent requests, let 429 sort it out) fails under sustained pressure:
the 2026-08-10 Ollama Pro run at CONCURRENCY=8 got 82% of 4088 calls throttled
because 8 in-flight requests to one model exceeded the tier's 3-concurrent-model
allowance.

`RateLimitedResponder` wraps ANY Responder and:

  1. Caps concurrent in-flight calls per (provider, model) key via a shared
     asyncio.Semaphore. Two Responders talking to the same model share one gate,
     no matter which arm or topology constructed them.
  2. Honours the `Retry-After` header on 429/503 responses. On rate-limit, sleeps
     the header's number of seconds (or exponential backoff capped at 60s if no
     header), retries up to `max_retries` before raising `ProviderRateLimited`.

Provider-agnostic on purpose: one `ProviderQuota` per tier per provider, one
`RateLimitedResponder` wraps any Responder. The next provider needs no new
interfaces, just a new quota helper.
"""

from __future__ import annotations

import asyncio
from dataclasses import dataclass
from typing import TYPE_CHECKING

from .model_call import ProviderStatusError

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


class ProviderRateLimited(RuntimeError):
    def __init__(self, key: str, attempts: int, detail: str = "") -> None:
        super().__init__(f"provider rate-limited after {attempts} attempts on {key}: {detail}")
        self.key = key
        self.attempts = attempts
        self.detail = detail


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
        raise ProviderRateLimited(self._key, self._quota.max_retries, last_detail)


__all__ = [
    "OllamaQuota",
    "ProviderQuota",
    "ProviderRateLimited",
    "RateLimitedResponder",
    "SemaphorePool",
]
