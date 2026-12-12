# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey

from __future__ import annotations

import hashlib

from .model_call import ModelRequest, ModelResponse, ModelUsage, joined_prompt


class DeterministicResponder:
    """A pure, seeded stand-in (CI mode). Same prompt + seed => same answer, no network — so
    the topology's WIRING is exercised reproducibly and replay/D-8 hold. It does NOT pretend
    to reason; it returns a stable canned answer derived from (seed, prompt, optional menu).
    The spec requires CI mode to never masquerade as the real demonstration; this responder is
    deliberately trivial so no one mistakes its output for model output."""

    def __init__(self, seed: int = 0, menu: list[str] | None = None) -> None:
        self._seed = seed
        self._menu = menu

    def _canned(self, prompt: str) -> str:
        """The seed-derived canned answer: a stable stub string, or a menu pick keyed by the hash.
        Private helper the merged `respond` and the async `arespond` both call; CI records key on its
        output, so it never changes shape."""
        h = hashlib.sha256(f"{self._seed}:{prompt}".encode()).hexdigest()
        if self._menu:
            return self._menu[int(h[:8], 16) % len(self._menu)]
        return f"stub[{self._seed}]:{h[:12]}"

    async def arespond(self, prompt: str) -> str:
        """Async sibling of `_canned` — pure delegation, kept as a private helper so the
        session-topology stand-in subclasses that override it for async behaviour still have a base to
        call. DeterministicResponder is already fast + synchronous; arespond just wraps `_canned`,
        keeping the byte-identical CI record contract."""
        return self._canned(prompt)

    async def respond(self, request: ModelRequest) -> ModelResponse:
        """The one model-call seam (stage 6, the merge). This responder has no system channel, so the
        system text folds into the prompt via `joined_prompt`, and the word-count `ModelUsage` is
        derived directly: model = this responder's class name, prompt_tokens =
        `len(joined_prompt(system, prompt).split())`, completion_tokens = `len(text.split())`,
        `wall_ms=0`, `estimated=True`. Runs synchronously INLINE — awaits nothing — so concurrent CI
        stand-ins still complete in a fixed order and the record stays byte-identical (N-DET-1 /
        conformance check 9)."""
        joined = joined_prompt(request.system, request.prompt)
        text = self._canned(joined)
        usage = ModelUsage(
            model=str(getattr(self, "_model", type(self).__name__)),
            prompt_tokens=len(joined.split()),
            completion_tokens=len(text.split()),
            wall_ms=0,
            estimated=True,  # word-count stand-in, not provider truth — marked in the data
        )
        return ModelResponse(text=text, usage=usage)
