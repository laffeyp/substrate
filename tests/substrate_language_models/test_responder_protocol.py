# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that any class with a `respond` is a Responder."""

import pytest

from substrate_language_models.deterministic_responder import DeterministicResponder
from substrate_language_models.model_call import (
    ModelRequest,
    ModelResponse,
    ModelUsage,
    Responder,
)


class Shouting:
    async def respond(self, request: ModelRequest) -> ModelResponse:
        usage = ModelUsage(model="shouting", prompt_tokens=0, completion_tokens=0, wall_ms=0)
        return ModelResponse(text=request.prompt.upper(), usage=usage)


@pytest.mark.parametrize("responder", [DeterministicResponder(seed=1), Shouting()])
def test_a_class_with_respond_is_a_responder_and_inherits_nothing(responder):
    assert isinstance(responder, Responder)
    assert Responder not in type(responder).__mro__
