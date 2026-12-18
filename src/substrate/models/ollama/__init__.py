# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The Ollama adapter: its Responder, its HTTP connection and its model introspection."""

from .connection import ollama_base_url
from .responder import OllamaResponder, ToolStreamEvent

__all__ = ["OllamaResponder", "ToolStreamEvent", "ollama_base_url"]
