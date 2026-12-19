# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Adapters for calling language models: Ollama, command-line programs, and stand-in Responders."""

# NOTE: in here, what is the above comment? we are in /models - Because I'm unclear what this does..
# It's confusingly named. Models are normally like data models, right, or object models of
# something, right? This is actually for interfacing with large language models. Right? And
# specifically, I think they need to be named by like, one is a llama, and then one is everything
# else. Right? It's not clear how it's organized in here or named.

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
