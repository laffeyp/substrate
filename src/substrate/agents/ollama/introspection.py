# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey

from __future__ import annotations

from ..model_capabilities import ContextTokensUnknown, DriverIntrospectionUnavailable


def context_tokens(endpoint: str, model: str) -> int:
    """Return the driver's advertised context window in tokens.

    Reads `POST <base>/api/show` with the responder's own model tag, then
    iterates `model_info` for the first key ending in `.context_length`.
    Bridge mapping: `substrate/process/WORKING_AGREEMENT.md` §"Ollama /api/show"
    (verified 2026-08-25). Family names — `llama.context_length`,
    `qwen2.context_length`, `deepseek4.context_length` — differ per model
    family, so the read never hardcodes a prefix. Raises `ContextTokensUnknown`
    when the response carries no matching key; raises `DriverIntrospectionUnavailable`
    when the daemon is unreachable, the body is malformed, or the request
    times out.
    """
    import httpx  # lazy: matches the /api/chat call site

    base = endpoint[: -len("/api/chat")]
    show_url = f"{base}/api/show"
    try:
        # metadata lookup, not model work: bounded
        resp = httpx.post(show_url, json={"name": model}, timeout=httpx.Timeout(30.0, connect=10.0))
        resp.raise_for_status()
        data = resp.json()
    except httpx.HTTPError as exc:
        raise DriverIntrospectionUnavailable(
            f"OllamaResponder.context_tokens: /api/show failed for {model!r}: {exc}"
        ) from exc
    except ValueError as exc:
        raise DriverIntrospectionUnavailable(
            f"OllamaResponder.context_tokens: /api/show returned unparseable body: {exc}"
        ) from exc
    model_info = data.get("model_info") if isinstance(data, dict) else None
    if not isinstance(model_info, dict):
        raise ContextTokensUnknown(
            f"OllamaResponder.context_tokens: {model!r} response has no model_info dict"
        )
    for key, value in model_info.items():
        if key.endswith(".context_length") and isinstance(value, int) and value > 0:
            return value
    raise ContextTokensUnknown(
        f"OllamaResponder.context_tokens: {model!r} model_info has no *.context_length key"
    )


def vision_capable(endpoint: str, model: str) -> bool:
    """Return whether the driver can read base64 image payloads (vision-tools).

    Reads `POST <base>/api/show` with the responder's own model tag, then reads the
    `capabilities` list. Returns True when the list contains the string `"vision"`, False
    when it is present without `"vision"`, and raises `ContextTokensUnknown` when the
    response carries no `capabilities` field. Same posture as `context_tokens`: probe each
    call, cache nothing.
    """
    import httpx  # lazy: matches the /api/chat call site

    base = endpoint[: -len("/api/chat")]
    show_url = f"{base}/api/show"
    try:
        # metadata lookup, not model work: bounded
        resp = httpx.post(show_url, json={"name": model}, timeout=httpx.Timeout(30.0, connect=10.0))
        resp.raise_for_status()
        data = resp.json()
    except httpx.HTTPError as exc:
        raise DriverIntrospectionUnavailable(
            f"OllamaResponder.vision_capable: /api/show failed for {model!r}: {exc}"
        ) from exc
    except ValueError as exc:
        raise DriverIntrospectionUnavailable(
            f"OllamaResponder.vision_capable: /api/show returned unparseable body: {exc}"
        ) from exc
    capabilities = data.get("capabilities") if isinstance(data, dict) else None
    if capabilities is None:
        raise ContextTokensUnknown(
            f"OllamaResponder.vision_capable: {model!r} response has no capabilities field"
        )
    return "vision" in capabilities
