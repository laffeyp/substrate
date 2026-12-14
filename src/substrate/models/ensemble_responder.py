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
        return await self._next().respond(request)


__all__ = ["EnsembleResponder"]
