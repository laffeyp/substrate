# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey

from __future__ import annotations

import asyncio
import json
import os
from collections.abc import AsyncIterator, Mapping

from ..model_call import ProviderStatusError, parse_retry_after
from ..model_capabilities import IntrospectionUnavailable


# Output cap for an OllamaResponder request when the caller sets none (): the
# request's own context window, `num_ctx`. No reply can outgrow the context, so this is the
# physical bound, not a guess at how long a model should work. Sprint 097 used 16,384, half the
# default context; Ollama counts a thinking model's reasoning against num_predict (ollama issues
# #16583, #17561), so a reasoning model that thought hard hit the cap and failed the turn with
# done_reason "length" and no answer. A looping small model still stops when the window fills.
#
# A cloud tag (`glm-5.2:cloud`, `qwen3-coder:480b-cloud`) gets no default cap: the provider runs the
# model and enforces its own output limit, which /api/show does not report and which sits below the
# context window. 2026-10-08: glm-5.2:cloud advertises a 1,048,576-token context, the console set
# num_ctx to 262,144, and the cloud refused num_predict=262144 with 400 "exceeds model's maximum
# output tokens (131072)" on every turn. With num_predict omitted the same model ran 9,409 tokens
# and stopped on its own; the cloud refuses num_predict=-1 ("max_tokens must be positive").


def is_ollama_cloud_model(model: str) -> bool:
    """True for an Ollama cloud tag: the tag after `:` is `cloud` or ends in `-cloud`."""
    name, _, tag = model.rpartition(":")
    return bool(name) and (tag == "cloud" or tag.endswith("-cloud"))


def ollama_base_url(base_url: str | None = None) -> str:
    """The Ollama server's base URL: `base_url`, else `OLLAMA_BASE_URL`, else localhost:11434.

    `OLLAMA_BASE_URL` lets a run reach Ollama across a boundary (the container test arena points it
    at host.docker.internal) without touching call sites. A trailing `/v1` from the old
    OpenAI-compat default is dropped; the native routes are `<base>/api/...`. The console's model
    listing and capability probe call this too, so one setting moves every Ollama call (lens
    audit F304).
    """
    base = (base_url or os.environ.get("OLLAMA_BASE_URL") or "http://localhost:11434").rstrip("/")
    return base[:-3] if base.endswith("/v1") else base


_LONGEST_WAIT = 60.0  # seconds; a turn does not sit silent longer than this on one busy reply


class _ServerError(Exception):
    def __init__(self, status: int, body: str) -> None:
        super().__init__(f"HTTP {status} body={body!r}")


def _check_status(model: str, status: int, headers: Mapping[str, str], body: str) -> None:
    """Sort a response status. 429 and 503 raise `ProviderStatusError`, which `_back_off` waits out
    or passes on. 5xx otherwise raises `_ServerError`, which the caller retries. Any other 4xx
    raises RuntimeError carrying the body, which names the provider's reason."""
    if status in (429, 503):
        raise ProviderStatusError(status, parse_retry_after(headers.get("Retry-After")), body)
    if status >= 500:
        raise _ServerError(status, body)
    if status >= 400:
        raise RuntimeError(f"OllamaResponder({model}) HTTP {status} body={body!r}")


async def _back_off(
    model: str, attempt: int, max_retries: int, exc: Exception, wait_when_busy: bool
) -> None:
    """Sleep 1s, 2s, 4s... before the next attempt, or the `Retry-After` a busy provider (429, 503)
    asked for. After the last attempt raise RuntimeError naming the attempt count and the final
    failure. A busy provider's own error is raised instead: after the last attempt, when it asks for
    more than `_LONGEST_WAIT`, and at once when a `RateLimitedResponder` does the waiting
    (`wait_when_busy` false)."""
    if isinstance(exc, ProviderStatusError):
        delay = exc.retry_after if exc.retry_after is not None else 1.0 * (2**attempt)
        if not wait_when_busy or attempt + 1 >= max_retries or delay > _LONGEST_WAIT:
            raise exc
        await asyncio.sleep(delay)
        return
    if attempt + 1 >= max_retries:
        raise RuntimeError(
            f"OllamaResponder({model}) failed after {max_retries} attempts: {exc!r}"
        ) from exc
    await asyncio.sleep(1.0 * (2**attempt))


async def post_chat(
    endpoint: str,
    headers: dict[str, str],
    payload: dict[str, object],
    *,
    model: str,
    max_retries: int,
    timeout: float | None,
    wait_when_busy: bool = False,
) -> dict[str, object]:
    """One POST to /api/chat, returning the parsed response. Retries up to `max_retries` attempts
    with 1s, 2s, 4s backoff on connection errors and on 5xx other than 503, and with
    `wait_when_busy` on 429 and 503 too (`_back_off`). No other status retries. The response body
    rides on every error, because Ollama's reason (unsupported model tag, context overflow,
    malformed payload) is only there."""
    import httpx  # lazy: the openai-compat optional extra; kernel/CI need not have it

    attempt = 0
    while True:
        try:
            async with httpx.AsyncClient(timeout=httpx.Timeout(timeout, connect=10.0)) as client:
                resp = await client.post(endpoint, headers=headers, json=payload)
            body = resp.text[:400] if resp.status_code >= 400 else ""
            _check_status(model, resp.status_code, resp.headers, body)
            data: dict[str, object] = resp.json()
            return data
        except (httpx.TransportError, _ServerError, ProviderStatusError) as exc:
            await _back_off(model, attempt, max_retries, exc, wait_when_busy)
            attempt += 1


async def stream_chat(
    endpoint: str,
    headers: dict[str, str],
    payload: dict[str, object],
    *,
    model: str,
    max_retries: int,
    timeout: float | None,
    wait_when_busy: bool = False,
) -> AsyncIterator[dict[str, object]]:
    """One POST to /api/chat with `stream: true`, yielding each NDJSON chunk as a parsed dict.
    The final line carries `done: true`; `OllamaResponder.streamed_reply` assembles the reply from
    the accumulated `content` and that line. Same retry policy as `post_chat`, until the first
    chunk is yielded: a retry after that would replay output the caller already read, so an error
    then re-raises at once. Blank lines are skipped."""
    import httpx

    payload["stream"] = True
    attempt = 0
    while True:
        yielded = False
        try:
            async with httpx.AsyncClient(timeout=httpx.Timeout(timeout, connect=10.0)) as client:
                async with client.stream("POST", endpoint, headers=headers, json=payload) as resp:
                    body = ""
                    if resp.status_code >= 400:
                        body = (await resp.aread()).decode("utf-8", "replace")[:400]
                    _check_status(model, resp.status_code, resp.headers, body)
                    async for line in resp.aiter_lines():
                        if not line.strip():
                            continue
                        chunk = json.loads(line)
                        data: dict[str, object] = chunk if isinstance(chunk, dict) else {}
                        yielded = True
                        yield data
            return
        except (httpx.TransportError, _ServerError, ProviderStatusError) as exc:
            if yielded:
                raise
            await _back_off(model, attempt, max_retries, exc, wait_when_busy)
            attempt += 1


def show_model(endpoint: str, model: str) -> dict[str, object]:
    """POST /api/show for `model` on the server `endpoint` (a `/api/chat` URL) belongs to, and
    return the parsed body, `{}` when it is not an object. Raises `IntrospectionUnavailable`
    when the server is unreachable, answers an error status, or returns an unparseable body. A
    metadata lookup, not model work, so the read is bounded at 30 s."""
    import httpx

    show_url = f"{endpoint[: -len('/api/chat')]}/api/show"
    try:
        resp = httpx.post(show_url, json={"name": model}, timeout=httpx.Timeout(30.0, connect=10.0))
        resp.raise_for_status()
        data = resp.json()
    except (httpx.HTTPError, ValueError) as exc:
        raise IntrospectionUnavailable(f"/api/show failed for {model!r}: {exc}") from exc
    return data if isinstance(data, dict) else {}
