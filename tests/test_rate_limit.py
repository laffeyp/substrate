# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Rate-limit shim spike (design DESIGN-2026-08-11-responder-rate-limit-shim.md),
pinned on the merged seam `respond_to` (stage 6, card 414).

The contract fold removes the `respond`/`arespond` seam these tests used to drive; the
wrapper's surviving model call is the async `respond_to(request) -> ModelResponse`, gated
IDENTICALLY to the old `arespond` — the same per-(provider, model) semaphore caps concurrency
and the same Retry-After / backoff loop honours 429/503, with the slot held only around each
in-flight call and released during the retry sleep (sprint 168 F1). The in-flight call is now
the inner responder's `respond_to`. Every assertion below moved onto `respond_to`: the gate is
per-key not per-wrapper, Retry-After is honoured on 429, exhaustion raises typed
ProviderRateLimited, the slot is released during retry-sleep, and distinct keys isolate.

No test exercised `arespond`'s sync-fallback (every double here defines the async seam), so
nothing was dropped in the migration — unlike card 413's ensemble, which had an explicit
fallback test with no `respond_to` analogue.
"""

from __future__ import annotations

import asyncio
from unittest.mock import MagicMock

import httpx
import pytest

from substrate.adapters.models import ModelRequest, ModelResponse, ModelUsage
from substrate.adapters.rate_limit import (
    OllamaQuota,
    ProviderQuota,
    ProviderRateLimited,
    RateLimitedResponder,
    _reset_semaphores_for_tests,
    _semaphores,
)


@pytest.fixture(autouse=True)
def _clean_semaphores():
    _reset_semaphores_for_tests()
    yield
    _reset_semaphores_for_tests()


class _CountingResponder:
    """A metered backend double whose respond_to blocks on an event so a test can hold
    requests open long enough to prove the semaphore counter matters. Returns a word-count
    stand-in ModelResponse once released — the shape the wrapper forwards unchanged."""

    def __init__(self):
        self.in_flight = 0
        self.peak_in_flight = 0
        self._release = asyncio.Event()

    async def respond_to(self, request: ModelRequest) -> ModelResponse:
        self.in_flight += 1
        self.peak_in_flight = max(self.peak_in_flight, self.in_flight)
        try:
            await self._release.wait()
            return ModelResponse(
                text="ok",
                usage=ModelUsage(
                    model="counting",
                    prompt_tokens=0,
                    completion_tokens=0,
                    wall_ms=0,
                    estimated=True,
                ),
            )
        finally:
            self.in_flight -= 1

    def release(self) -> None:
        self._release.set()


class _Failing429Responder:
    """A metered backend double whose respond_to always raises HTTPStatusError with a
    Retry-After header, so the wrapper exercises its 429 retry loop."""

    def __init__(self, retry_after: str | None = "3"):
        self.attempts = 0
        self._retry_after = retry_after

    async def respond_to(self, request: ModelRequest) -> ModelResponse:
        self.attempts += 1
        headers = {}
        if self._retry_after is not None:
            headers["Retry-After"] = self._retry_after
        response = httpx.Response(status_code=429, headers=headers)
        raise httpx.HTTPStatusError("rate-limited", request=MagicMock(), response=response)


def test_ollama_quota_tiers_match_public_docs():
    assert OllamaQuota.free().max_concurrent_per_model == 1
    assert OllamaQuota.pro().max_concurrent_per_model == 3
    assert OllamaQuota.max_tier().max_concurrent_per_model == 10
    assert OllamaQuota.local().max_concurrent_per_model == 16


def test_two_wrappers_share_semaphore_for_same_key():
    quota = ProviderQuota(max_concurrent_per_model=2)
    inner = _CountingResponder()
    a = RateLimitedResponder(inner, key="ollama:test-model", quota=quota)
    b = RateLimitedResponder(inner, key="ollama:test-model", quota=quota)

    async def _run():
        # Fire four concurrent requests split across the two wrappers. Cap is 2,
        # so peak_in_flight must never exceed 2.
        tasks = [
            asyncio.create_task(a.respond_to(ModelRequest(prompt="x"))),
            asyncio.create_task(a.respond_to(ModelRequest(prompt="y"))),
            asyncio.create_task(b.respond_to(ModelRequest(prompt="z"))),
            asyncio.create_task(b.respond_to(ModelRequest(prompt="w"))),
        ]
        await asyncio.sleep(0.05)  # let scheduling settle
        assert inner.in_flight <= 2, "gate should cap at 2 across both wrappers"
        assert inner.peak_in_flight == 2
        inner.release()
        await asyncio.gather(*tasks)

    asyncio.run(_run())


def test_wrapper_honours_retry_after_header():
    quota = ProviderQuota(max_concurrent_per_model=1, max_retries=3)
    inner = _Failing429Responder(retry_after="2")
    wrapper = RateLimitedResponder(inner, key="ollama:rate-hit", quota=quota)

    sleeps: list[float] = []

    async def _fake_sleep(delay: float):
        sleeps.append(delay)

    async def _run():
        import substrate.adapters.rate_limit as rl_module

        real_sleep = asyncio.sleep
        rl_module.asyncio.sleep = _fake_sleep  # type: ignore[assignment]
        try:
            with pytest.raises(ProviderRateLimited):
                await wrapper.respond_to(ModelRequest(prompt="prompt"))
        finally:
            rl_module.asyncio.sleep = real_sleep  # type: ignore[assignment]

    asyncio.run(_run())
    # Three attempts fail, so three sleep calls — all should honour the header (2.0s).
    assert sleeps == [2.0, 2.0, 2.0], f"expected Retry-After=2 honoured, got {sleeps}"
    assert inner.attempts == 3


def test_wrapper_raises_typed_after_exhaustion():
    quota = ProviderQuota(max_concurrent_per_model=1, max_retries=2)
    inner = _Failing429Responder(retry_after="0")
    wrapper = RateLimitedResponder(inner, key="ollama:exhausted", quota=quota)

    async def _run():
        with pytest.raises(ProviderRateLimited) as excinfo:
            await wrapper.respond_to(ModelRequest(prompt="prompt"))
        assert excinfo.value.key == "ollama:exhausted"
        assert excinfo.value.attempts == 2

    asyncio.run(_run())


def test_semaphore_released_during_retry_sleep_lets_peer_progress():
    """F1 regression pin (Sprint 168, external review F1). The pre-fix shim wrapped the
    entire retry loop in `async with sem:`; a 429 sleep pinned the slot while nothing
    was in flight. Under sustained 429 the 2026-08-10 N=300 Pro run collapsed to 82%
    throttled because three workers sleeping on 429 pinned all three Pro-tier slots
    simultaneously.

    This test proves the fix: with a per-key cap of 1, a first worker gets 429 and
    starts sleeping. A second worker (a healthy peer) should be able to acquire the
    slot during the first's sleep — proving the slot is released during retry-sleep.
    A pre-fix implementation would deadlock this test because the first worker's
    sleep would pin the only slot until the retry budget exhausted."""
    quota = ProviderQuota(max_concurrent_per_model=1, max_retries=3)
    failing = _Failing429Responder(retry_after="1")
    healthy = _CountingResponder()

    a = RateLimitedResponder(failing, key="ollama:shared-slot", quota=quota)
    b = RateLimitedResponder(healthy, key="ollama:shared-slot", quota=quota)

    # Track when the healthy peer entered its inner call vs when the failing worker
    # exited (raised). If the fix is in place, the healthy peer enters DURING the
    # failing worker's retry-sleep — before the failing worker finishes exhausting.
    healthy_entered_at: list[float] = []
    failing_exited_at: list[float] = []
    fake_time = [0.0]

    real_sleep_ref = asyncio.sleep  # capture before we monkey-patch

    async def _fake_sleep(delay: float):
        # Advance a fake clock, but yield to the event loop so peer tasks can run
        # during the "sleep." A pure return would monopolize the loop and hide the
        # slot-hold behavior this test is designed to expose.
        fake_time[0] += delay
        await real_sleep_ref(0.01)

    orig_respond_to = healthy.respond_to

    async def _tracked_respond_to(request: ModelRequest) -> ModelResponse:
        healthy_entered_at.append(fake_time[0])
        # Immediately release so the test finishes fast.
        healthy.release()
        return await orig_respond_to(request)

    healthy.respond_to = _tracked_respond_to  # type: ignore[assignment,method-assign]

    async def _run():
        import substrate.adapters.rate_limit as rl_module

        real_sleep = asyncio.sleep
        rl_module.asyncio.sleep = _fake_sleep  # type: ignore[assignment]
        try:
            ta = asyncio.create_task(a.respond_to(ModelRequest(prompt="failing")))
            # Give the failing worker a scheduling tick to acquire the slot first.
            await real_sleep(0.01)
            tb = asyncio.create_task(b.respond_to(ModelRequest(prompt="healthy")))
            try:
                await ta
            except ProviderRateLimited:
                failing_exited_at.append(fake_time[0])
            await tb
        finally:
            rl_module.asyncio.sleep = real_sleep  # type: ignore[assignment]

    asyncio.run(_run())

    # Healthy peer entered before the failing worker exhausted retries.
    assert healthy_entered_at, "healthy peer should have entered the inner call"
    assert failing_exited_at, "failing worker should have raised ProviderRateLimited"
    assert healthy_entered_at[0] < failing_exited_at[0], (
        f"healthy peer entered at t={healthy_entered_at[0]} but failing worker did not "
        f"exit until t={failing_exited_at[0]} — the slot was pinned during retry sleep, "
        f"which is the pre-Sprint-168 slot-holding bug."
    )


def test_semaphore_key_isolation():
    quota = ProviderQuota(max_concurrent_per_model=1)
    inner_a = _CountingResponder()
    inner_b = _CountingResponder()
    a = RateLimitedResponder(inner_a, key="ollama:model-a", quota=quota)
    b = RateLimitedResponder(inner_b, key="ollama:model-b", quota=quota)

    async def _run():
        # Different keys => independent semaphores. Both should be in-flight at once
        # even though each key's cap is 1.
        ta = asyncio.create_task(a.respond_to(ModelRequest(prompt="x")))
        tb = asyncio.create_task(b.respond_to(ModelRequest(prompt="y")))
        await asyncio.sleep(0.05)
        assert inner_a.in_flight == 1
        assert inner_b.in_flight == 1
        inner_a.release()
        inner_b.release()
        await asyncio.gather(ta, tb)

    asyncio.run(_run())
    # Two distinct semaphores registered.
    assert "ollama:model-a" in _semaphores
    assert "ollama:model-b" in _semaphores
    assert _semaphores["ollama:model-a"] is not _semaphores["ollama:model-b"]
