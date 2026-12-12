# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""EnsembleResponder: one Responder that routes each successive call to the next of several backing
Responders, round-robin from index 0, so call K goes to the backer at index K mod N.

The counter is a plain int with no lock. Concurrent calls on one EnsembleResponder race on it and
still route, with an uneven spread."""

from __future__ import annotations

from collections.abc import Sequence

from .model_call import ModelRequest, ModelResponse, Responder


class EnsembleResponder:
    """A Responder that cycles through a list of backend Responders on each successive call.
    Each `respond(request)` invocation routes to the next backend in round-robin order
    (index 0, 1, ..., N-1, 0, 1, ...) and forwards that backend's `ModelResponse` unchanged — an
    ensemble adds routing, not accounting. Sprint 157b; folded onto the one model-call seam (stage
    6).
    """

    def __init__(self, responders: Sequence[Responder]) -> None:
        if not responders:
            raise ValueError("EnsembleResponder needs at least one backing Responder")
        self._responders: tuple[Responder, ...] = tuple(responders)
        self._counter = 0

    def __len__(self) -> int:
        return len(self._responders)

    def _next(self) -> Responder:
        r = self._responders[self._counter % len(self._responders)]
        self._counter += 1
        return r

    async def respond(self, request: ModelRequest) -> ModelResponse:
        """The one model-call seam (stage 6, the merge). Advances the round-robin counter — exactly
        one wrapped call per invocation — and forwards DIRECTLY to the chosen backend's `respond`.
        The backend is typed `Responder`, so the call resolves statically through the type, not a
        runtime capability probe or a cast scaffold. The result is the backend's own
        `ModelResponse`, unchanged."""
        return await self._next().respond(request)


__all__ = ["EnsembleResponder"]
