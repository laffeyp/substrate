# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""A Responder that answers each prompt with text derived from a seed; it calls no model."""

from __future__ import annotations

import hashlib

from .model_call import ModelRequest, ModelResponse, ModelUsage, joined_prompt


class DeterministicResponder:
    def __init__(self, seed: int = 0, menu: list[str] | None = None) -> None:
        self._seed = seed
        self._menu = menu

    def _canned(self, prompt: str) -> str:
        h = hashlib.sha256(f"{self._seed}:{prompt}".encode()).hexdigest()
        if self._menu:
            return self._menu[int(h[:8], 16) % len(self._menu)]
        return f"stub[{self._seed}]:{h[:12]}"

    async def arespond(self, prompt: str) -> str:
        return self._canned(prompt)

    async def respond(self, request: ModelRequest) -> ModelResponse:
        joined = joined_prompt(request.system, request.prompt)
        text = self._canned(joined)
        usage = ModelUsage(
            model=type(self).__name__,
            prompt_tokens=len(joined.split()),
            completion_tokens=len(text.split()),
            wall_ms=0,
            estimated=True,
        )
        return ModelResponse(text=text, usage=usage)
