# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The Responders of a conversation's two sides: the example's stand-ins, or one model for both."""

from __future__ import annotations

from example_topologies.responders import model_responder
from substrate_language_models.model_call import Responder

TURN_MAX_TOKENS = 1024


def speaker_responders(
    model: str | None, stand_ins: tuple[Responder, Responder]
) -> tuple[Responder, Responder]:
    if model is None:
        return stand_ins
    responder = model_responder(model, max_tokens=TURN_MAX_TOKENS)
    return responder, responder
