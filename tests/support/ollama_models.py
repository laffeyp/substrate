# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Skips a real-model test when Ollama cannot be reached or lacks a model the test names."""

from __future__ import annotations

import httpx
import pytest

from substrate_language_models.ollama.connection import ollama_base_url


def require_models(*models: str) -> None:
    try:
        listing = httpx.get(f"{ollama_base_url()}/v1/models", timeout=4).json()
    except (httpx.HTTPError, ValueError) as exc:
        pytest.skip(f"real-model demo skipped — Ollama not reachable ({type(exc).__name__})")
    present = {model["id"] for model in listing.get("data") or []}
    missing = [model for model in models if model not in present]
    if missing:
        pytest.skip(f"real-model demo skipped — model(s) absent: {', '.join(missing)}")
