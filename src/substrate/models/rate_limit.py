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

if TYPE_CHECKING:
    from ..agents.model_call import ModelRequest, ModelResponse, Responder


@dataclass(frozen=True)
class ProviderQuota:
    """One provider tier's capacity descriptors. Static; construct once per (provider, tier).

    `max_concurrent_per_model` is the hard cap on in-flight requests to any single model
    from this provider at this tier. The per-model semaphore uses this counter.

    `max_rpm` and `max_tpm` are optional — Ollama Cloud publishes concurrent-model caps
    but not RPM/TPM; OpenAI + Anthropic publish RPM + TPM. When populated, a future
    extension of the wrapper can add a token-bucket layer; today only the concurrent cap
    is enforced.

    `max_retries` is the wrapper's cap on 429/503 retry count before raising
    `ProviderRateLimited`. Ten is enough to weather a normal rate-limit burst
    (10 × ~5s retry-after ≈ 50s total wait) without pinning a worker forever."""

    max_concurrent_per_model: int
    max_rpm: int | None = None
    max_tpm: int | None = None
    max_retries: int = 10


class OllamaQuota:
    """Ollama Cloud tier limits (pooyagolchian.com/blog/ollama-cloud-pricing-hardware-
    requirements-2026, devtoolhub.com/ollama-cloud-free-vs-pro-limits-pricing-2026).
    The published limit is `concurrent models` — how many DIFFERENT models can be loaded
    at once. Interpreted here as `concurrent requests per model` because the runner's
    binding constraint is fanout to a single model, not distinct-model count. When Ollama
    revises limits, update the classmethods; the shape stays."""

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
        """Local Ollama (no cloud, no rate limit). The default `OLLAMA_NUM_PARALLEL=1`
        queues serially inside the daemon; caller sets a wider cap when the model fits
        multiple contexts in memory. Cap at 16 as a runaway backstop."""
        return ProviderQuota(max_concurrent_per_model=16)


class ProviderRateLimited(RuntimeError):
    """Raised when `RateLimitedResponder` exhausts `max_retries` under sustained
    rate-limit pressure. IS-A RuntimeError so existing broad handlers keep working;
    typed so the runner's `_classify_cell_error` can map it to a first-class reason
    string in the shared `_HARNESS_REASONS` closed set (once `REASON_RATE_LIMITED`
    ratifies through the vocab halt)."""

    def __init__(self, key: str, attempts: int, detail: str = "") -> None:
        super().__init__(f"provider rate-limited after {attempts} attempts on {key}: {detail}")
        self.key = key
        self.attempts = attempts
        self.detail = detail


class SemaphorePool:
    """One `asyncio.Semaphore` per key, owned by the object that built the pool. Every
    `RateLimitedResponder` constructed with the same pool and the same key shares ONE gate,
    so two wrappers for the same model share one cap no matter which arm or topology built
    them. Keys are strings like "ollama:qwen2.5-coder:7b". A test builds its own pool; there
    is no process-wide table to reset."""

    def __init__(self) -> None:
        self._semaphores: dict[str, asyncio.Semaphore] = {}

    def semaphore_for(self, key: str, capacity: int) -> asyncio.Semaphore:
        """Return the semaphore for `key`, creating it at `capacity` on first request.
        A later request with a different capacity silently keeps the first (the semaphore
        is created once, and a mismatch is not detected). Static tier config means every
        wrapper for one key should agree."""
        if key not in self._semaphores:
            self._semaphores[key] = asyncio.Semaphore(capacity)
        return self._semaphores[key]


class RateLimitedResponder:
    """Wraps ANY Responder with per-(provider, model) concurrency capping + Retry-After
    honour on 429/503. Implements the `Responder` protocol so callers use it identically
    to any other Responder; the wrapper is invisible to the topology. The one model-call
    `respond(request)` is capped by the semaphore; the gate is async by construction.
    """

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
        # Semaphore lazily on first async call — asyncio.Semaphore construction
        # requires an event loop (may not exist at __init__ time in some callers).

    @property
    def key(self) -> str:
        return self._key

    async def respond(self, request: ModelRequest) -> ModelResponse:
        """The one model-call seam (stage 6, the merge): the SAME per-(provider, model) semaphore
        caps concurrent in-flight calls and the SAME Retry-After / backoff loop honours 429/503, with
        the in-flight call the inner responder's `respond`. `self._inner` is typed `Responder`, so the
        forward resolves statically — no `getattr` probe, no `cast`. The slot is held ONLY around each
        in-flight call and released during the retry sleep (F1: before, a 429 sleep pinned
        the slot while nothing was in flight, and the 2026-08-10 N=300 Pro run collapsed to 82%
        throttled because three workers sleeping on 429 pinned all three Pro-tier slots), so a
        sleeping worker never pins a tier slot. Returns the inner responder's `ModelResponse`
        unchanged — the wrapper caps concurrency, it does not transform the answer or its usage. Raises
        `ProviderRateLimited` if `max_retries` attempts all rate-limit."""
        import httpx

        sem = self._gates.semaphore_for(self._key, self._quota.max_concurrent_per_model)
        last_detail = ""
        for attempt in range(self._quota.max_retries):
            # Hold the slot ONLY around the actual in-flight call; the retry sleep happens outside
            # the semaphore scope so a sleeping worker does not pin a slot.
            async with sem:
                try:
                    return await self._inner.respond(request)
                except httpx.HTTPStatusError as exc:
                    if exc.response.status_code not in (429, 503):
                        raise
                    retry_after = _parse_retry_after(exc.response.headers.get("Retry-After"))
                    delay = retry_after if retry_after is not None else min(60.0, 2.0**attempt)
                    last_detail = f"HTTP {exc.response.status_code} attempt {attempt + 1}"
                except RuntimeError as exc:
                    # OllamaResponder wraps httpx errors in RuntimeError with the status code in the
                    # message. Fallback parse for that shape (same as `arespond`).
                    msg = str(exc).lower()
                    if "429" not in msg and "503" not in msg:
                        raise
                    delay = min(60.0, 2.0**attempt)
                    last_detail = f"RuntimeError attempt {attempt + 1}: {str(exc)[:120]}"
            await asyncio.sleep(delay)
        raise ProviderRateLimited(self._key, self._quota.max_retries, last_detail)


def _parse_retry_after(header: str | None) -> float | None:
    """Retry-After per RFC 7231 §7.1.3: either a decimal number of seconds, or an
    HTTP-date. Only the number form is parsed here (HTTP-date is rare in practice and
    adds a date-parsing dependency). Returns None if the header is missing or
    unparseable — caller falls back to exponential backoff."""
    if not header:
        return None
    try:
        return float(header)
    except (TypeError, ValueError):
        return None


__all__ = [
    "OllamaQuota",
    "ProviderQuota",
    "ProviderRateLimited",
    "RateLimitedResponder",
    "SemaphorePool",
]
