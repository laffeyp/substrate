# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey

from __future__ import annotations

from msgspec import Struct


# ── The model-call seam's records (stage 6) ──────────────────────────────────────────────────
# Homed here, the bottom data layer, so the merged `Responder` Protocol in `protocols` can name
# them (protocols -> types is a downward import) and `api` can re-export that one Responder
# (api sits below models in the layers contract, so it could not reach a record living in
# models). Frozen, RFC-8785-encodable, no run state — like the envelope above. `models.models`
# re-exports all three, so `from substrate.models import ModelRequest` keeps working.


class ModelUsage(Struct, frozen=True):
    """Per-model-call resource usage, emitted as an application event at the Responder seam so token
    counts and latency land on the inner record — the measurement the seam used to throw away.
    Tokens + wall time + the model id. No money is tracked anywhere: these are local / subscription
    models, so there is no per-call dollar amount and never will be. A
    DeterministicResponder reports wall_ms=0 and word-count token estimates so a CI record stays
    byte-stable; a real OllamaResponder reports Ollama's own prompt_eval_count / eval_count and an
    inference-only wall time. `estimated` is True when the counts are a word-count stand-in rather
    than provider truth, so a reader tells them apart from the DATA, not by parsing the model string.
    All fields RFC-8785-encodable, so the event rides the bus like any other application kind
    (Producer-declared, not a reserved substrate.* kind — the ToolCall precedent)."""

    model: str
    prompt_tokens: int
    completion_tokens: int
    wall_ms: int  # INFERENCE latency (prompt-eval + generation); excludes model load — see _usage
    estimated: bool = False  # True = word-count stand-in, not provider truth

    def total_tokens(self) -> int:
        """prompt + completion. A method, not a field, so it never lands on the wire (the durable
        facts are the two counts; the sum is derived)."""
        return self.prompt_tokens + self.completion_tokens


class ModelRequest(Struct, frozen=True):
    """One model call's input, as a value (stage 6 — Branch by Abstraction over the model
    seam). `system` is a FIELD each adapter's `respond` reads: a responder with a system channel
    passes `request.system` to the provider natively, one without folds it into the prompt with
    `joined_prompt`. `images` is a tuple of base64 payloads a vision-capable driver reads; empty for
    text-only calls. Frozen and RFC-8785-encodable like the rest of the seam's records; it holds no
    run state."""

    prompt: str
    system: str = ""
    images: tuple[str, ...] = ()


class ModelResponse(Struct, frozen=True):
    """One model call's output, as a value: the answer text plus its `ModelUsage` (stage 6, card
    395 — the merge). Every `respond` returns usage, so a caller never branches between a metered
    and an unmetered path. Frozen; `usage` is the same `ModelUsage` the old metered path emits."""

    text: str
    usage: ModelUsage
    thinking: str = ""
