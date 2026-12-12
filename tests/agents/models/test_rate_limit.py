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

import httpx
import pytest

from substrate.agents.model_call import ModelRequest, ModelResponse, ModelUsage, ProviderStatusError
from substrate.agents.rate_limit import (
    OllamaQuota,
    ProviderQuota,
    ProviderRateLimited,
    RateLimitedResponder,
    SemaphorePool,
)


@pytest.fixture
def gates() -> SemaphorePool:
    """A fresh pool per test: no cross-test bleed, nothing module-global to reset."""
    return SemaphorePool()


class _CountingResponder:
    """A metered backend double whose respond_to blocks on an event so a test can hold
    requests open long enough to prove the semaphore counter matters. Returns a word-count
    stand-in ModelResponse once released — the shape the wrapper forwards unchanged."""

    def __init__(self):
        self.in_flight = 0
        self.peak_in_flight = 0
        self._release = asyncio.Event()

    async def respond(self, request: ModelRequest) -> ModelResponse:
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
    """A metered backend double whose respond_to always raises ProviderStatusError with a
    Retry-After value, so the wrapper exercises its 429 retry loop."""

    def __init__(self, retry_after: str | None = "3", status: int = 429):
        self.attempts = 0
        self._retry_after = None if retry_after is None else float(retry_after)
        self._status = status

    async def respond(self, request: ModelRequest) -> ModelResponse:
        self.attempts += 1
        raise ProviderStatusError(self._status, self._retry_after, "slow down")


class _RaisingResponder:
    def __init__(self, error: Exception):
        self.attempts = 0
        self._error = error

    async def respond(self, request: ModelRequest) -> ModelResponse:
        self.attempts += 1
        raise self._error


def test_ollama_quota_tiers_match_public_docs():
    assert OllamaQuota.free().max_concurrent_per_model == 1
    assert OllamaQuota.pro().max_concurrent_per_model == 3
    assert OllamaQuota.max_tier().max_concurrent_per_model == 10
    assert OllamaQuota.local().max_concurrent_per_model == 16


def test_two_wrappers_share_semaphore_for_same_key(gates):
    quota = ProviderQuota(max_concurrent_per_model=2)
    inner = _CountingResponder()
    a = RateLimitedResponder(inner, key="ollama:test-model", quota=quota, gates=gates)
    b = RateLimitedResponder(inner, key="ollama:test-model", quota=quota, gates=gates)

    async def _run():
        # Fire four concurrent requests split across the two wrappers. Cap is 2,
        # so peak_in_flight must never exceed 2.
        tasks = [
            asyncio.create_task(a.respond(ModelRequest(prompt="x"))),
            asyncio.create_task(a.respond(ModelRequest(prompt="y"))),
            asyncio.create_task(b.respond(ModelRequest(prompt="z"))),
            asyncio.create_task(b.respond(ModelRequest(prompt="w"))),
        ]
        await asyncio.sleep(0.05)  # let scheduling settle
        assert inner.in_flight <= 2, "gate should cap at 2 across both wrappers"
        assert inner.peak_in_flight == 2
        inner.release()
        await asyncio.gather(*tasks)

    asyncio.run(_run())


def test_wrapper_honours_retry_after_header(gates):
    quota = ProviderQuota(max_concurrent_per_model=1, max_retries=3)
    inner = _Failing429Responder(retry_after="2")
    wrapper = RateLimitedResponder(inner, key="ollama:rate-hit", quota=quota, gates=gates)

    sleeps: list[float] = []

    async def _fake_sleep(delay: float):
        sleeps.append(delay)

    async def _run():
        import substrate.agents.rate_limit as rl_module

        real_sleep = asyncio.sleep
        rl_module.asyncio.sleep = _fake_sleep  # type: ignore[assignment]
        try:
            with pytest.raises(ProviderRateLimited):
                await wrapper.respond(ModelRequest(prompt="prompt"))
        finally:
            rl_module.asyncio.sleep = real_sleep  # type: ignore[assignment]

    asyncio.run(_run())
    # Three attempts fail, so three sleep calls — all should honour the header (2.0s).
    assert sleeps == [2.0, 2.0, 2.0], f"expected Retry-After=2 honoured, got {sleeps}"
    assert inner.attempts == 3


def test_wrapper_raises_typed_after_exhaustion(gates):
    quota = ProviderQuota(max_concurrent_per_model=1, max_retries=2)
    inner = _Failing429Responder(retry_after="0")
    wrapper = RateLimitedResponder(inner, key="ollama:exhausted", quota=quota, gates=gates)

    async def _run():
        with pytest.raises(ProviderRateLimited) as excinfo:
            await wrapper.respond(ModelRequest(prompt="prompt"))
        assert excinfo.value.key == "ollama:exhausted"
        assert excinfo.value.attempts == 2

    asyncio.run(_run())


def test_semaphore_released_during_retry_sleep_lets_peer_progress(gates):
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

    a = RateLimitedResponder(failing, key="ollama:shared-slot", quota=quota, gates=gates)
    b = RateLimitedResponder(healthy, key="ollama:shared-slot", quota=quota, gates=gates)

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

    orig_respond = healthy.respond

    async def _tracked_respond(request: ModelRequest) -> ModelResponse:
        healthy_entered_at.append(fake_time[0])
        # Immediately release so the test finishes fast.
        healthy.release()
        return await orig_respond(request)

    healthy.respond = _tracked_respond  # type: ignore[assignment,method-assign]

    async def _run():
        import substrate.agents.rate_limit as rl_module

        real_sleep = asyncio.sleep
        rl_module.asyncio.sleep = _fake_sleep  # type: ignore[assignment]
        try:
            ta = asyncio.create_task(a.respond(ModelRequest(prompt="failing")))
            # Give the failing worker a scheduling tick to acquire the slot first.
            await real_sleep(0.01)
            tb = asyncio.create_task(b.respond(ModelRequest(prompt="healthy")))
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


def test_semaphore_key_isolation(gates):
    quota = ProviderQuota(max_concurrent_per_model=1)
    inner_a = _CountingResponder()
    inner_b = _CountingResponder()
    a = RateLimitedResponder(inner_a, key="ollama:model-a", quota=quota, gates=gates)
    b = RateLimitedResponder(inner_b, key="ollama:model-b", quota=quota, gates=gates)

    async def _run():
        # Different keys => independent semaphores. Both should be in-flight at once
        # even though each key's cap is 1.
        ta = asyncio.create_task(a.respond(ModelRequest(prompt="x")))
        tb = asyncio.create_task(b.respond(ModelRequest(prompt="y")))
        await asyncio.sleep(0.05)
        assert inner_a.in_flight == 1
        assert inner_b.in_flight == 1
        inner_a.release()
        inner_b.release()
        await asyncio.gather(ta, tb)

    asyncio.run(_run())
    # Two distinct semaphores registered.
    assert gates._semaphores.keys() == {"ollama:model-a", "ollama:model-b"}
    assert gates._semaphores["ollama:model-a"] is not gates._semaphores["ollama:model-b"]


def test_one_pool_two_wrappers_never_exceed_the_cap(gates):
    """The shared-gate invariant: two wrappers for one key built through ONE pool hold ONE
    semaphore, so 6 concurrent calls across both never put more than the cap in flight."""
    cap = 2
    quota = ProviderQuota(max_concurrent_per_model=cap)
    inner = _CountingResponder()
    a = RateLimitedResponder(inner, key="ollama:one-model", quota=quota, gates=gates)
    b = RateLimitedResponder(inner, key="ollama:one-model", quota=quota, gates=gates)

    async def _run():
        tasks = [
            asyncio.create_task((a if i % 2 == 0 else b).respond(ModelRequest(prompt=str(i))))
            for i in range(6)
        ]
        await asyncio.sleep(0.05)
        assert inner.in_flight == cap
        inner.release()
        await asyncio.gather(*tasks)
        assert inner.peak_in_flight == cap

    asyncio.run(_run())
    assert list(gates._semaphores) == ["ollama:one-model"]


def test_two_pools_are_independent():
    """No cross-test bleed: a fresh pool holds none of another pool's gates, and the same key in
    two pools gets two semaphores (what `_reset_semaphores_for_tests` used to guarantee)."""
    pool_a, pool_b = SemaphorePool(), SemaphorePool()

    async def _run():
        sem_a = pool_a.semaphore_for("ollama:m", 1)
        sem_b = pool_b.semaphore_for("ollama:m", 1)
        assert sem_a is not sem_b
        assert pool_a.semaphore_for("ollama:m", 5) is sem_a  # capacity-wins-first, same pool

    asyncio.run(_run())
    assert SemaphorePool()._semaphores == {}


@pytest.mark.parametrize(
    "error",
    [
        RuntimeError("OllamaResponder(m) HTTP 400 body='num_ctx 4290 is not 429 or 503'"),
        RuntimeError("OllamaResponder(m) failed after 3 attempts: ConnectError('port 5030')"),
        httpx.HTTPStatusError(
            "rate-limited",
            request=httpx.Request("POST", "http://ollama.test/api/chat"),
            response=httpx.Response(429, headers={"Retry-After": "2"}),
        ),
    ],
    ids=["429-in-a-400-body", "503-in-a-connection-text", "httpx-status-error"],
)
async def test_only_a_provider_status_error_is_retried(
    gates: SemaphorePool, monkeypatch: pytest.MonkeyPatch, error: Exception
) -> None:
    slept: list[float] = []

    async def fake_sleep(delay: float) -> None:
        slept.append(delay)

    monkeypatch.setattr("substrate.agents.rate_limit.asyncio.sleep", fake_sleep)
    inner = _RaisingResponder(error)
    wrapper = RateLimitedResponder(
        inner,
        key="ollama:text",
        quota=ProviderQuota(max_concurrent_per_model=1, max_retries=3),
        gates=gates,
    )

    with pytest.raises(type(error)) as raised:
        await wrapper.respond(ModelRequest(prompt="prompt"))

    assert raised.value is error
    assert inner.attempts == 1
    assert slept == []


async def test_a_503_without_retry_after_backs_off_by_doubling(
    gates: SemaphorePool, monkeypatch: pytest.MonkeyPatch
) -> None:
    slept: list[float] = []

    async def fake_sleep(delay: float) -> None:
        slept.append(delay)

    monkeypatch.setattr("substrate.agents.rate_limit.asyncio.sleep", fake_sleep)
    inner = _Failing429Responder(retry_after=None, status=503)
    wrapper = RateLimitedResponder(
        inner,
        key="ollama:backoff",
        quota=ProviderQuota(max_concurrent_per_model=1, max_retries=3),
        gates=gates,
    )

    with pytest.raises(ProviderRateLimited, match="HTTP 503 attempt 3"):
        await wrapper.respond(ModelRequest(prompt="prompt"))

    assert slept == [1.0, 2.0, 4.0]
    assert inner.attempts == 3
