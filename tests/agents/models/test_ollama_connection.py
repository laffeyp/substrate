# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""One Ollama connection (card A12): the retry policy `post_chat` and `stream_chat` share, the
typed 429/503 failure, and the single `/api/show` read, against an in-process httpx transport."""

from __future__ import annotations

import json
from collections.abc import Callable

import httpx
import pytest

from substrate.agents.model_call import ModelRequest, ProviderStatusError
from substrate.agents.model_capabilities import IntrospectionUnavailable
from substrate.agents.ollama.connection import post_chat, show_model, stream_chat
from substrate.agents.ollama.responder import OllamaResponder
from substrate.agents.rate_limit import ProviderQuota, RateLimitedResponder, SemaphorePool

ENDPOINT = "http://ollama.test/api/chat"
OK = {"message": {"content": "hi"}, "done": True}


def _serve(
    monkeypatch: pytest.MonkeyPatch, handler: Callable[[httpx.Request], httpx.Response]
) -> list[httpx.Request]:
    seen: list[httpx.Request] = []

    def respond(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        return handler(request)

    real = httpx.AsyncClient
    monkeypatch.setattr(
        httpx, "AsyncClient", lambda **kw: real(transport=httpx.MockTransport(respond), **kw)
    )
    return seen


def _no_sleep(monkeypatch: pytest.MonkeyPatch) -> list[float]:
    slept: list[float] = []

    async def fake(delay: float) -> None:
        slept.append(delay)

    monkeypatch.setattr("substrate.agents.ollama.connection.asyncio.sleep", fake)
    return slept


async def _post(retries: int = 3) -> dict[str, object]:
    return await post_chat(ENDPOINT, {}, {"model": "m"}, model="m", max_retries=retries, timeout=5)


async def _stream(retries: int = 3) -> list[dict[str, object]]:
    chunks = stream_chat(ENDPOINT, {}, {"model": "m"}, model="m", max_retries=retries, timeout=5)
    return [chunk async for chunk in chunks]


@pytest.mark.parametrize("status", [429, 503])
async def test_post_raises_provider_status_error_at_once(
    monkeypatch: pytest.MonkeyPatch, status: int
) -> None:
    slept = _no_sleep(monkeypatch)
    seen = _serve(
        monkeypatch, lambda _: httpx.Response(status, headers={"Retry-After": "7"}, text="busy")
    )

    with pytest.raises(ProviderStatusError) as raised:
        await _post()

    assert (raised.value.status, raised.value.retry_after, raised.value.body) == (
        status,
        7.0,
        "busy",
    )
    assert len(seen) == 1
    assert slept == []


@pytest.mark.parametrize("status", [429, 503])
async def test_stream_raises_provider_status_error_at_once(
    monkeypatch: pytest.MonkeyPatch, status: int
) -> None:
    slept = _no_sleep(monkeypatch)
    seen = _serve(monkeypatch, lambda _: httpx.Response(status, text="busy"))

    with pytest.raises(ProviderStatusError) as raised:
        await _stream()

    assert (raised.value.status, raised.value.retry_after) == (status, None)
    assert len(seen) == 1
    assert slept == []


async def test_post_retries_a_500_with_backoff_then_returns(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    slept = _no_sleep(monkeypatch)
    replies = iter(
        [httpx.Response(500, text="boom"), httpx.Response(502), httpx.Response(200, json=OK)]
    )
    seen = _serve(monkeypatch, lambda _: next(replies))

    assert await _post() == OK
    assert len(seen) == 3
    assert slept == [1.0, 2.0]


async def test_stream_retries_a_500_then_yields_the_chunks(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    _no_sleep(monkeypatch)
    ndjson = json.dumps({"message": {"content": "a"}}) + "\n\n" + json.dumps(OK) + "\n"
    replies = iter([httpx.Response(500, text="boom"), httpx.Response(200, text=ndjson)])
    seen = _serve(monkeypatch, lambda _: next(replies))

    chunks = await _stream()

    assert chunks == [{"message": {"content": "a"}}, OK]
    assert len(seen) == 2


async def test_post_gives_up_after_max_retries_naming_the_body(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    slept = _no_sleep(monkeypatch)
    seen = _serve(monkeypatch, lambda _: httpx.Response(500, text="model crashed"))

    with pytest.raises(RuntimeError, match=r"failed after 3 attempts.*model crashed"):
        await _post()

    assert len(seen) == 3
    assert slept == [1.0, 2.0]


async def test_post_retries_a_connection_error(monkeypatch: pytest.MonkeyPatch) -> None:
    slept = _no_sleep(monkeypatch)

    def refuse(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("refused", request=request)

    seen = _serve(monkeypatch, refuse)

    with pytest.raises(RuntimeError, match=r"failed after 2 attempts.*refused"):
        await _post(retries=2)

    assert len(seen) == 2
    assert slept == [1.0]


@pytest.mark.parametrize("call", [_post, _stream])
async def test_a_client_error_raises_once_with_the_body(
    monkeypatch: pytest.MonkeyPatch, call: Callable[[], object]
) -> None:
    slept = _no_sleep(monkeypatch)
    seen = _serve(monkeypatch, lambda _: httpx.Response(400, text="exceeds maximum output tokens"))

    with pytest.raises(RuntimeError, match=r"HTTP 400.*exceeds maximum output tokens"):
        await call()  # type: ignore[misc]

    assert len(seen) == 1
    assert slept == []


async def test_a_stream_error_after_the_first_chunk_is_not_retried(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    slept = _no_sleep(monkeypatch)

    class Dies(httpx.AsyncByteStream):
        async def __aiter__(self):  # type: ignore[no-untyped-def]
            yield b'{"message": {"content": "a"}}\n'
            raise httpx.ReadError("cut")

    seen = _serve(monkeypatch, lambda _: httpx.Response(200, stream=Dies()))
    got: list[dict[str, object]] = []

    with pytest.raises(httpx.ReadError):
        async for chunk in stream_chat(
            ENDPOINT, {}, {"model": "m"}, model="m", max_retries=3, timeout=5
        ):
            got.append(chunk)

    assert got == [{"message": {"content": "a"}}]
    assert len(seen) == 1
    assert slept == []


async def test_the_rate_limiter_is_the_one_retry_for_429(monkeypatch: pytest.MonkeyPatch) -> None:
    replies = iter(
        [httpx.Response(429, headers={"Retry-After": "3"}), httpx.Response(200, json=OK)]
    )
    seen = _serve(monkeypatch, lambda _: next(replies))
    slept = _no_sleep(monkeypatch)
    wrapper = RateLimitedResponder(
        OllamaResponder("m", base_url="http://ollama.test", wait_when_busy=False),
        key="ollama:m",
        quota=ProviderQuota(max_concurrent_per_model=1, max_retries=3),
        gates=SemaphorePool(),
    )

    response = await wrapper.respond(ModelRequest(prompt="p"))

    assert response.text == "hi"
    assert len(seen) == 2
    assert slept == [3.0]


async def test_a_429_in_a_400_body_is_one_post_and_not_a_rate_limit(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    seen = _serve(monkeypatch, lambda _: httpx.Response(400, text="context 429 tokens too long"))
    slept = _no_sleep(monkeypatch)
    wrapper = RateLimitedResponder(
        OllamaResponder("m", base_url="http://ollama.test", wait_when_busy=False),
        key="ollama:m",
        quota=ProviderQuota(max_concurrent_per_model=1, max_retries=3),
        gates=SemaphorePool(),
    )

    with pytest.raises(RuntimeError, match=r"HTTP 400.*429 tokens") as raised:
        await wrapper.respond(ModelRequest(prompt="p"))

    assert not isinstance(raised.value, ProviderStatusError)
    assert len(seen) == 1
    assert slept == []


def test_show_model_posts_to_the_servers_show_route(monkeypatch: pytest.MonkeyPatch) -> None:
    calls: list[tuple[str, object]] = []

    def post(url: str, json: object, timeout: object) -> httpx.Response:
        calls.append((url, json))
        return httpx.Response(
            200, json={"capabilities": ["vision"]}, request=httpx.Request("POST", url)
        )

    monkeypatch.setattr(httpx, "post", post)

    assert show_model(ENDPOINT, "m") == {"capabilities": ["vision"]}
    assert calls == [("http://ollama.test/api/show", {"name": "m"})]


def test_show_model_failure_is_driver_introspection_unavailable(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def post(url: str, json: object, timeout: object) -> httpx.Response:
        return httpx.Response(404, request=httpx.Request("POST", url))

    monkeypatch.setattr(httpx, "post", post)

    with pytest.raises(IntrospectionUnavailable, match="/api/show failed for 'm'"):
        show_model(ENDPOINT, "m")


@pytest.mark.parametrize("status", [429, 503])
async def test_a_responder_on_its_own_waits_out_a_busy_provider(
    monkeypatch: pytest.MonkeyPatch, status: int
) -> None:
    slept = _no_sleep(monkeypatch)
    replies = iter(
        [httpx.Response(status, headers={"Retry-After": "3"}), httpx.Response(200, json=OK)]
    )
    seen = _serve(monkeypatch, lambda _: next(replies))

    response = await OllamaResponder("m", base_url="http://ollama.test").respond(
        ModelRequest(prompt="p")
    )

    assert response.text == "hi"
    assert len(seen) == 2
    assert slept == [3.0]


async def test_a_streamed_turn_waits_out_a_busy_provider(monkeypatch: pytest.MonkeyPatch) -> None:
    slept = _no_sleep(monkeypatch)
    replies = iter([httpx.Response(503), httpx.Response(200, text=json.dumps(OK) + "\n")])
    _serve(monkeypatch, lambda _: next(replies))
    responder = OllamaResponder("m", base_url="http://ollama.test")

    assert [chunk async for chunk in responder.astream_chat("p")] == [OK]
    assert slept == [1.0]


async def test_a_provider_that_stays_busy_fails_with_its_status(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    slept = _no_sleep(monkeypatch)
    seen = _serve(monkeypatch, lambda _: httpx.Response(429, text="slow down"))

    with pytest.raises(ProviderStatusError, match="slow down"):
        await OllamaResponder("m", base_url="http://ollama.test").respond(ModelRequest(prompt="p"))

    assert len(seen) == 3
    assert slept == [1.0, 2.0]


async def test_a_wait_longer_than_a_minute_fails_at_once(monkeypatch: pytest.MonkeyPatch) -> None:
    slept = _no_sleep(monkeypatch)
    seen = _serve(monkeypatch, lambda _: httpx.Response(429, headers={"Retry-After": "3600"}))

    with pytest.raises(ProviderStatusError):
        await OllamaResponder("m", base_url="http://ollama.test").respond(ModelRequest(prompt="p"))

    assert len(seen) == 1
    assert slept == []
