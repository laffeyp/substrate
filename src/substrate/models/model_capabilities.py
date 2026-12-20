# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The old path of `substrate_language_models.model_capabilities`."""

from substrate_language_models.model_capabilities import (
    CommandMetadata,
    ContextLengthUnknown,
    IntrospectionUnavailable,
    ModelIntrospection,
    StreamingResponder,
    ToolCallingResponder,
    VisionCapable,
)

__all__ = [
    "CommandMetadata",
    "ContextLengthUnknown",
    "IntrospectionUnavailable",
    "ModelIntrospection",
    "StreamingResponder",
    "ToolCallingResponder",
    "VisionCapable",
]
