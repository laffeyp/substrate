# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey

from __future__ import annotations

from typing import Protocol, runtime_checkable

from msgspec import Struct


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


@runtime_checkable
class Responder(Protocol):
    """The application-layer model seam: turn a `ModelRequest` into a `ModelResponse` (the answer
    text plus its `ModelUsage`). A Producer depends on this, not on a concrete model — CI hands it a
    deterministic stand-in, the walkthrough a real local LLM. One always-metered async method: the
    sync and metered duplicates folded into it (stage 6, the `Responder` interface), so a caller never
    branches between a metered and an unmetered path and a blocking implementation is wrapped once at
    the edge. NOT a kernel primitive (the runtime never sees it); it lives among the structural
    protocols because, like Producer and View, the user implements it by shape. `runtime_checkable`
    tests only the presence of `respond` (signatures are ignored), which is why the narrow capability
    Protocols in `substrate.agents.model_capabilities` — `ToolCallingResponder`, `StreamingResponder` — state the
    extra capabilities and an adapter declares which it holds. The records (`ModelRequest`,
    `ModelResponse`) live in `substrate.types`, below this module, so naming them here needs no upward
    import; the reference adapters (DeterministicResponder, OllamaResponder) live in
    `substrate.reference`."""

    async def respond(self, request: ModelRequest) -> ModelResponse: ...


class ProviderStatusError(RuntimeError):
    """A provider answered a model call with a status that asks the caller to wait: 429 or 503.
    `retry_after` is the `Retry-After` header in seconds, None when the header is absent or not a
    number; `body` is the first 400 characters of the response. `RateLimitedResponder` is the one
    place that retries it."""

    def __init__(self, status: int, retry_after: float | None, body: str) -> None:
        super().__init__(f"provider returned HTTP {status}: body={body!r}")
        self.status = status
        self.retry_after = retry_after
        self.body = body


def parse_retry_after(header: str | None) -> float | None:
    """`Retry-After` per RFC 7231 section 7.1.3 as seconds. Only the decimal-seconds form is read;
    the HTTP-date form returns None, as does a missing or unparseable header."""
    if not header:
        return None
    try:
        return float(header)
    except (TypeError, ValueError):
        return None


def joined_prompt(system: str, prompt: str) -> str:
    """The one string a responder with no system channel receives: the system text, a blank line,
    then the prompt (§ P.3). No system text leaves the prompt unchanged."""
    return f"{system}\n\n{prompt}" if system else prompt
