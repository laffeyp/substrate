# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The Responder for the model an example is told to use with `--model`."""

from __future__ import annotations

from substrate_language_models.model_call import Responder
from substrate_language_models.ollama.responder import OllamaResponder


def model_responder(
    model: str,
    *,
    system: str | None = None,
    temperature: float = 0.0,
    max_tokens: int = 0,
    seed: int | None = None,
) -> Responder:
    return OllamaResponder(
        model, system=system, temperature=temperature, max_tokens=max_tokens, seed=seed
    )
