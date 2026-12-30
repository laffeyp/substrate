# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""HTTP calls to an Ollama server: chat, retried with back-off, and one model's details."""

from __future__ import annotations

import asyncio
import json
import os
from collections.abc import AsyncGenerator, Mapping

from ..exceptions import IntrospectionUnavailableError, ProviderStatusError
from ..model_call import parse_retry_after
from .exceptions import _ServerError


def is_ollama_cloud_model(model: str) -> bool:
    name, _, tag = model.rpartition(":")
    return bool(name) and (tag == "cloud" or tag.endswith("-cloud"))


def ollama_base_url(base_url: str | None = None) -> str:
    base = (base_url or os.environ.get("OLLAMA_BASE_URL") or "http://localhost:11434").rstrip("/")
    return base[:-3] if base.endswith("/v1") else base


_LONGEST_WAIT = 60.0


def _check_status(model: str, status: int, headers: Mapping[str, str], body: str) -> None:
    if status in (429, 503):
        raise ProviderStatusError(status, parse_retry_after(headers.get("Retry-After")), body)
    if status >= 500:
        raise _ServerError(status, body)
    if status >= 400:
        raise RuntimeError(f"OllamaResponder({model}) HTTP {status} body={body!r}")


async def _back_off(
    model: str, attempt: int, max_retries: int, exc: Exception, *, wait_when_busy: bool
) -> None:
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
    import httpx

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
            await _back_off(model, attempt, max_retries, exc, wait_when_busy=wait_when_busy)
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
) -> AsyncGenerator[dict[str, object]]:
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
            await _back_off(model, attempt, max_retries, exc, wait_when_busy=wait_when_busy)
            attempt += 1


def show_model(endpoint: str, model: str) -> dict[str, object]:
    import httpx

    show_url = f"{endpoint[: -len('/api/chat')]}/api/show"
    try:
        resp = httpx.post(show_url, json={"name": model}, timeout=httpx.Timeout(30.0, connect=10.0))
        resp.raise_for_status()
        data = resp.json()
    except (httpx.HTTPError, ValueError) as exc:
        raise IntrospectionUnavailableError(f"/api/show failed for {model!r}: {exc}") from exc
    return data if isinstance(data, dict) else {}
