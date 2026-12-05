# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""EnsembleResponder — sprint 157b.

One Responder object that internally routes each successive call to a distinct backend
Responder, so a best-of-N loop that today writes

    responders = [OllamaResponder(m, ...) for m in models]
    ... responders[slot % len(responders)] ...

can instead write

    ensemble = EnsembleResponder([OllamaResponder(m, ...) for m in models])
    ... ensemble ...  # one object, cycles per call

and get the same heterogeneous-ensemble behaviour without the caller managing per-slot indexing.
The roadmap card scopes this alongside the ensemble-arm shape in the SWE-bench confirmatory
matrix (`swebench_repair_arm` with a heterogeneous `models` list): that path still uses the
per-slot list today, but new topologies (delegate flows, tool-loop
agents) can drop the modulo bookkeeping and hold one Responder.

Cycling is deterministic (round-robin from index 0), not random — a caller who wants
random-sample-per-call ensembles composes a different Responder. Round-robin makes the ensemble's
model contribution auditable on the record (call K used model at index K mod N) without any
seeded RNG state.

Concurrency: the counter is a plain int, not lock-protected. The substrate runtime is
single-threaded async; concurrent `arespond` calls on the SAME EnsembleResponder from different
producers would race on the counter (still legal, just non-deterministic distribution). In
practice the per-slot best-of-N pattern awaits each call inside the slot's coroutine, so no
concurrent calls to the same ensemble land. A caller that needs strict ordering under
concurrency wraps the counter externally.
"""

from __future__ import annotations

from collections.abc import Sequence

from .models import ModelRequest, ModelResponse, Responder


class EnsembleResponder:
    """A Responder that cycles through a list of backend Responders on each successive call.
    Each `respond(request)` invocation routes to the next backend in round-robin order
    (index 0, 1, ..., N-1, 0, 1, ...) and forwards that backend's `ModelResponse` unchanged — an
    ensemble adds routing, not accounting. Sprint 157b; folded onto the one model-call seam (stage 6).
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
        one wrapped call per invocation — and forwards DIRECTLY to the chosen backend's `respond`. The
        backend is typed `Responder`, so the call resolves statically through the type, not a runtime
        capability probe or a cast scaffold. The result is the backend's own `ModelResponse`,
        unchanged."""
        return await self._next().respond(request)


__all__ = ["EnsembleResponder"]
