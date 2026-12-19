# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""What an Ollama model reports about itself: its context length and whether it reads images."""

from __future__ import annotations

from ..exceptions import ContextLengthUnknownError
from .connection import show_model


def context_tokens(endpoint: str, model: str) -> int:
    model_info = show_model(endpoint, model).get("model_info")
    if not isinstance(model_info, dict):
        raise ContextLengthUnknownError(
            f"OllamaResponder.context_tokens: {model!r} response has no model_info dict"
        )
    for key, value in model_info.items():
        if key.endswith(".context_length") and isinstance(value, int) and value > 0:
            return value
    raise ContextLengthUnknownError(
        f"OllamaResponder.context_tokens: {model!r} model_info has no *.context_length key"
    )


def vision_capable(endpoint: str, model: str) -> bool:
    capabilities = show_model(endpoint, model).get("capabilities")
    if not isinstance(capabilities, list):
        raise ContextLengthUnknownError(
            f"OllamaResponder.vision_capable: {model!r} response has no capabilities field"
        )
    return "vision" in capabilities
