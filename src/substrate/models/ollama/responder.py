# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The old path of `substrate_language_models.ollama.responder`."""

from substrate_language_models.ollama.responder import (
    OllamaResponder,
    ToolStreamEvent,
    ollama_think_field,
)

__all__ = ["OllamaResponder", "ToolStreamEvent", "ollama_think_field"]
