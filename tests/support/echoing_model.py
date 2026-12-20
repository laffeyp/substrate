# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""A stand-in Responder that answers with its prompt, so a record shows what a model was asked."""

from __future__ import annotations

from substrate_language_models.model_call import ModelRequest, ModelResponse

from .model_call_stubs import USAGE


class Echoes:
    async def respond(self, request: ModelRequest) -> ModelResponse:
        return ModelResponse(text=request.prompt, usage=USAGE)
