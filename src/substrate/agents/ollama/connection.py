# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey

from __future__ import annotations

import json
import os
from collections.abc import AsyncIterator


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


def post_chat(
    endpoint: str,
    headers: dict[str, str],
    payload: dict[str, object],
    *,
    model: str,
    max_retries: int,
    timeout: float | None,
) -> dict[str, object]:
    """One POST to /api/chat with simple geometric retry, returning the parsed response dict.
    `max_retries` attempts, 1s/2s/4s backoff, then raise. Rate limits are a real error —
    halting the sweep is the honest response. The 8-attempt 429 marathon (2026-08-09) was a
    compensation for wrong concurrency; it hid systemic failure as slow progress. Reverted.

    2026-08-09 diagnostics fix: on an HTTPStatusError, capture the response body in the
    raised RuntimeError. Pre-fix the error carried only `Client error '400 Bad Request' for
    url` — Ollama's actual reason (unsupported model tag, context overflow, malformed
    payload) was thrown away. On pass 1 that hid the SYSTEMIC bug that every drafter call to
    the ensemble cloud tags was returning 400 with a specific body reason, silently."""
    import time

    import httpx  # lazy: the openai-compat optional extra; kernel/CI need not have it

    last_exc: Exception | None = None
    last_body: str = ""
    for attempt in range(max_retries):
        try:
            resp = httpx.post(
                endpoint,
                headers=headers,
                json=payload,
                timeout=httpx.Timeout(timeout, connect=10.0),
            )
            if resp.status_code >= 400:
                last_body = resp.text[:400]
            resp.raise_for_status()
            data: dict[str, object] = resp.json()
            return data
        except httpx.HTTPError as exc:
            last_exc = exc
            if attempt < max_retries - 1:
                time.sleep(1.0 * (2**attempt))
    body_note = f" body={last_body!r}" if last_body else ""
    raise RuntimeError(
        f"OllamaResponder({model}) failed after {max_retries} attempts: {last_exc!r}{body_note}"
    )


async def post_chat_async(
    endpoint: str,
    headers: dict[str, str],
    payload: dict[str, object],
    *,
    model: str,
    max_retries: int,
    timeout: float | None,
) -> dict[str, object]:
    """Async sibling of `post_chat`. Same simple geometric retry (2026-08-09 halt-on-error
    rewrite): `max_retries` attempts, 1s/2s/4s backoff, then raise. Rate-limit halting is the
    honest response. Same response-body capture as `post_chat` (see its docstring)."""
    import asyncio as _asyncio

    import httpx

    last_exc: Exception | None = None
    last_body: str = ""
    for attempt in range(max_retries):
        try:
            async with httpx.AsyncClient(timeout=httpx.Timeout(timeout, connect=10.0)) as client:
                resp = await client.post(endpoint, headers=headers, json=payload)
            if resp.status_code >= 400:
                last_body = resp.text[:400]
            resp.raise_for_status()
            data: dict[str, object] = resp.json()
            return data
        except httpx.HTTPError as exc:
            last_exc = exc
            if attempt < max_retries - 1:
                await _asyncio.sleep(1.0 * (2**attempt))
    body_note = f" body={last_body!r}" if last_body else ""
    raise RuntimeError(
        f"OllamaResponder({model}) failed after {max_retries} attempts: {last_exc!r}{body_note}"
    )


async def stream_chat(
    endpoint: str,
    headers: dict[str, str],
    payload: dict[str, object],
    *,
    model: str,
    max_retries: int,
    timeout: float | None,
) -> AsyncIterator[dict[str, object]]:
    """One POST to /api/chat with `stream: true`, yielding each NDJSON chunk as a parsed dict
    . The final line carries `done: true`; `streamed_reply` assembles the reply
     from the accumulated `content` and that line.

     Same simple geometric retry as `post_chat_async`: `max_retries` attempts, 1s/2s/4s backoff,
     then the same RuntimeError. A stream is different in one way — once a line has been yielded a
     retry would replay the caller's reasoning, so an error after the first yield re-raises at once.
     Blank lines are skipped; every other line is `json.loads`-ed."""
    import asyncio as _asyncio

    import httpx

    payload["stream"] = True
    last_exc: Exception | None = None
    last_body: str = ""
    for attempt in range(max_retries):
        yielded = False
        try:
            async with httpx.AsyncClient(timeout=httpx.Timeout(timeout, connect=10.0)) as client:
                async with client.stream("POST", endpoint, headers=headers, json=payload) as resp:
                    if resp.status_code >= 400:
                        last_body = (await resp.aread()).decode("utf-8", "replace")[:400]
                    resp.raise_for_status()
                    async for line in resp.aiter_lines():
                        if not line.strip():
                            continue
                        chunk = json.loads(line)
                        data: dict[str, object] = chunk if isinstance(chunk, dict) else {}
                        yielded = True
                        yield data
            return
        except httpx.HTTPError as exc:
            if yielded:
                # A retry here would duplicate output the caller already read.
                raise
            last_exc = exc
            if attempt < max_retries - 1:
                await _asyncio.sleep(1.0 * (2**attempt))
    body_note = f" body={last_body!r}" if last_body else ""
    raise RuntimeError(
        f"OllamaResponder({model}) failed after {max_retries} attempts: {last_exc!r}{body_note}"
    )
