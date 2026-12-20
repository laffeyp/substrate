# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the per-key concurrency cap of RateLimitedResponder and its retries on 429 and 503."""

from __future__ import annotations

import asyncio

import httpx
import pytest

from substrate_language_models.exceptions import ProviderRateLimitedError, ProviderStatusError
from substrate_language_models.model_call import ModelRequest, ModelResponse, ModelUsage
from substrate_language_models.rate_limit import (
    OllamaQuota,
    ProviderQuota,
    RateLimitedResponder,
    SemaphorePool,
)


@pytest.fixture
def gates() -> SemaphorePool:
    return SemaphorePool()


class _CountingResponder:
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
        tasks = [
            asyncio.create_task(a.respond(ModelRequest(prompt="x"))),
            asyncio.create_task(a.respond(ModelRequest(prompt="y"))),
            asyncio.create_task(b.respond(ModelRequest(prompt="z"))),
            asyncio.create_task(b.respond(ModelRequest(prompt="w"))),
        ]
        await asyncio.sleep(0.05)
        assert inner.in_flight <= 2, "gate should cap at 2 across both wrappers"
        assert inner.peak_in_flight == 2
        inner.release()
        await asyncio.gather(*tasks)

    asyncio.run(_run())


async def test_wrapper_honours_retry_after_header(gates, monkeypatch):
    slept = []

    async def fake_sleep(delay):
        slept.append(delay)

    monkeypatch.setattr("substrate_language_models.rate_limit.asyncio.sleep", fake_sleep)
    inner = _Failing429Responder(retry_after="2")
    quota = ProviderQuota(max_concurrent_per_model=1, max_retries=3)
    wrapper = RateLimitedResponder(inner, key="ollama:rate-hit", quota=quota, gates=gates)

    with pytest.raises(ProviderRateLimitedError):
        await wrapper.respond(ModelRequest(prompt="prompt"))

    assert slept == [2.0, 2.0, 2.0]
    assert inner.attempts == 3


def test_wrapper_raises_typed_after_exhaustion(gates):
    quota = ProviderQuota(max_concurrent_per_model=1, max_retries=2)
    inner = _Failing429Responder(retry_after="0")
    wrapper = RateLimitedResponder(inner, key="ollama:exhausted", quota=quota, gates=gates)

    async def _run():
        with pytest.raises(ProviderRateLimitedError) as excinfo:
            await wrapper.respond(ModelRequest(prompt="prompt"))
        assert excinfo.value.key == "ollama:exhausted"
        assert excinfo.value.attempts == 2

    asyncio.run(_run())


async def test_a_wait_for_the_provider_frees_the_slot_for_another_call(gates, monkeypatch):
    is_waiting, may_go_on = asyncio.Event(), asyncio.Event()

    async def fake_sleep(_delay):
        is_waiting.set()
        await may_go_on.wait()

    monkeypatch.setattr("substrate_language_models.rate_limit.asyncio.sleep", fake_sleep)
    quota = ProviderQuota(max_concurrent_per_model=1, max_retries=1)
    healthy = _CountingResponder()
    healthy.release()
    busy_call = RateLimitedResponder(
        _Failing429Responder(), key="ollama:shared-slot", quota=quota, gates=gates
    )
    healthy_call = RateLimitedResponder(healthy, key="ollama:shared-slot", quota=quota, gates=gates)

    async def answer_while_the_other_waits():
        await is_waiting.wait()
        try:
            async with asyncio.timeout(5):
                return await healthy_call.respond(ModelRequest(prompt="healthy"))
        finally:
            may_go_on.set()

    failure, reply = await asyncio.gather(
        busy_call.respond(ModelRequest(prompt="failing")),
        answer_while_the_other_waits(),
        return_exceptions=True,
    )

    assert isinstance(failure, ProviderRateLimitedError)
    assert reply.text == "ok"


def test_semaphore_key_isolation(gates):
    quota = ProviderQuota(max_concurrent_per_model=1)
    inner_a = _CountingResponder()
    inner_b = _CountingResponder()
    a = RateLimitedResponder(inner_a, key="ollama:model-a", quota=quota, gates=gates)
    b = RateLimitedResponder(inner_b, key="ollama:model-b", quota=quota, gates=gates)

    async def _run():
        ta = asyncio.create_task(a.respond(ModelRequest(prompt="x")))
        tb = asyncio.create_task(b.respond(ModelRequest(prompt="y")))
        await asyncio.sleep(0.05)
        assert inner_a.in_flight == 1
        assert inner_b.in_flight == 1
        inner_a.release()
        inner_b.release()
        await asyncio.gather(ta, tb)

    asyncio.run(_run())


def test_one_pool_two_wrappers_never_exceed_the_cap(gates):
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


def test_two_pools_are_independent():
    pool_a, pool_b = SemaphorePool(), SemaphorePool()

    async def _run():
        sem_a = pool_a.semaphore_for("ollama:m", 1)
        sem_b = pool_b.semaphore_for("ollama:m", 1)
        assert sem_a is not sem_b
        assert pool_a.semaphore_for("ollama:m", 5) is sem_a

    asyncio.run(_run())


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

    monkeypatch.setattr("substrate_language_models.rate_limit.asyncio.sleep", fake_sleep)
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

    monkeypatch.setattr("substrate_language_models.rate_limit.asyncio.sleep", fake_sleep)
    inner = _Failing429Responder(retry_after=None, status=503)
    wrapper = RateLimitedResponder(
        inner,
        key="ollama:backoff",
        quota=ProviderQuota(max_concurrent_per_model=1, max_retries=3),
        gates=gates,
    )

    with pytest.raises(ProviderRateLimitedError, match="HTTP 503 attempt 3"):
        await wrapper.respond(ModelRequest(prompt="prompt"))

    assert slept == [1.0, 2.0, 4.0]
    assert inner.attempts == 3
