# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey

from __future__ import annotations

from ..model_capabilities import ContextTokensUnknown
from .connection import show_model


def context_tokens(endpoint: str, model: str) -> int:
    """Return the driver's advertised context window in tokens.

    Reads `/api/show` for the responder's own model tag, then
    iterates `model_info` for the first key ending in `.context_length`.
    Bridge mapping: `substrate/process/WORKING_AGREEMENT.md` §"Ollama /api/show"
    (verified 2026-08-25). Family names — `llama.context_length`,
    `qwen2.context_length`, `deepseek4.context_length` — differ per model
    family, so the read never hardcodes a prefix. Raises `ContextTokensUnknown`
    when the response carries no matching key; raises `DriverIntrospectionUnavailable`
    when the Ollama server is unreachable, the body is malformed, or the request
    times out.
    """
    model_info = show_model(endpoint, model).get("model_info")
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

    Reads `/api/show` for the responder's own model tag, then reads the
    `capabilities` list. Returns True when the list contains the string `"vision"`, False
    when it is present without `"vision"`, and raises `ContextTokensUnknown` when the
    response carries no `capabilities` field. Same posture as `context_tokens`: probe each
    call, cache nothing.
    """
    capabilities = show_model(endpoint, model).get("capabilities")
    if not isinstance(capabilities, list):
        raise ContextTokensUnknown(
            f"OllamaResponder.vision_capable: {model!r} response has no capabilities field"
        )
    return "vision" in capabilities
