# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Adapters for calling language models: Ollama, command-line programs, and stand-in Responders."""

from .deterministic_responder import DeterministicResponder
from .exceptions import (
    ContextLengthUnknown,
    ContextLengthUnknownError,
    IntrospectionUnavailable,
    IntrospectionUnavailableError,
    ProviderRateLimited,
    ProviderRateLimitedError,
    ProviderStatusError,
)
from .model_call import ModelRequest, ModelResponse, ModelUsage, Responder, joined_prompt
from .model_capabilities import (
    CommandMetadata,
    ModelIntrospection,
    StreamingResponder,
    ToolCallingResponder,
    VisionCapable,
)
from .rate_limit import OllamaQuota, ProviderQuota, RateLimitedResponder, SemaphorePool
from .token_count import CLAUDE_FACTOR, count_tokens

__all__ = [
    "CLAUDE_FACTOR",
    "CommandMetadata",
    "ContextLengthUnknown",
    "ContextLengthUnknownError",
    "DeterministicResponder",
    "IntrospectionUnavailable",
    "IntrospectionUnavailableError",
    "ModelIntrospection",
    "ModelRequest",
    "ModelResponse",
    "ModelUsage",
    "OllamaQuota",
    "ProviderQuota",
    "ProviderRateLimited",
    "ProviderRateLimitedError",
    "ProviderStatusError",
    "RateLimitedResponder",
    "Responder",
    "SemaphorePool",
    "StreamingResponder",
    "ToolCallingResponder",
    "VisionCapable",
    "count_tokens",
    "joined_prompt",
]
