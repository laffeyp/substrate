# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The command-line adapter: a model's own program run as a Responder, and its stream parsers."""

from .exceptions import HarnessStreamError
from .responder import CommandLineResponder
from .stream_parsers import (
    CLAUDE_STREAM_JSON,
    StreamReply,
    StreamText,
    StreamThinking,
    StreamToolCall,
    StreamToolResult,
    StreamUsage,
)

__all__ = [
    "CLAUDE_STREAM_JSON",
    "CommandLineResponder",
    "HarnessStreamError",
    "StreamReply",
    "StreamText",
    "StreamThinking",
    "StreamToolCall",
    "StreamToolResult",
    "StreamUsage",
]
