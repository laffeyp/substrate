# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Frozen copy of the pre-stage-6 model-call seam (`call_responder` family), preserved as the
byte-identity reference after the live functions were removed in card 407c. Do not edit to track
live code; it is the 'before.' Mirrors the pre*.py snapshot convention."""

import asyncio

from substrate.agents.deterministic_responder import DeterministicResponder
from substrate.agents.model_call import ModelUsage, Responder


def _has_system_channel(responder: object) -> bool:
    """Session vocabulary v0.4 (§ P.3): whether a responder takes system text as `system=`."""
    return bool(getattr(responder, "system_channel", False))


def joined_prompt(system: str, prompt: str) -> str:
    """The one string a responder with no system channel receives: the system text, a blank line,
    then the prompt (§ P.3). No system text leaves the prompt unchanged."""
    return f"{system}\n\n{prompt}" if system else prompt


async def call_responder(responder: Responder, prompt: str, *, system: str = "") -> str:
    """Invoke a Responder from inside an async Producer WITHOUT blocking the event loop.

    A real responder (OllamaResponder, any network/IO-backed model) does blocking I/O. Calling it
    directly serializes every Producer on the single event loop — so the substrate's headline
    property (N candidates streaming concurrently; "wall-clock latency drops because nothing is
    sequential that doesn't have to be") is NOT realized on the real-model path: the candidates run
    one after another. Offload the blocking call to a worker thread so the loop stays free and the
    Producers genuinely overlap.

    A responder that exposes an async `arespond` (OllamaResponder does) is awaited DIRECTLY — real
    network I/O over httpx.AsyncClient, genuinely cancellable, so a cancelled Producer cancels the
    request rather than orphaning a worker thread (which `asyncio.to_thread` cannot cancel, stalling
    process shutdown up to the responder timeout — REVIEW.md kernel-correctness-1).

    DeterministicResponder is pure CPU and instant; it is called SYNCHRONOUSLY here (no thread, and
    this coroutine then completes without awaiting, so it never yields control). That is deliberate:
    in CI the deterministic stand-ins must complete in a fixed order so concurrent Producers produce
    a byte-identical record (N-DET-1 / conformance check 9). A blocking custom responder (pure-code
    transform, etc.) still offloads to a thread for concurrency. So: async real responders are
    cancellable; stand-ins stay sync (determinism); other blocking responders offload.
    """
    if system and _has_system_channel(responder):
        return str(await responder.arespond(prompt, system=system))  # type: ignore[attr-defined]
    prompt = joined_prompt(system, prompt)
    arespond = getattr(responder, "arespond", None)
    if callable(arespond):
        return str(await arespond(prompt))
    if isinstance(responder, DeterministicResponder):
        return responder.respond(prompt)
    return await asyncio.to_thread(responder.respond, prompt)


async def call_responder_metered(
    responder: Responder, prompt: str, *, system: str = ""
) -> tuple[str, ModelUsage]:
    """Like `call_responder`, but also returns a `ModelUsage` for the call — emit it from the Producer
    so the inner record carries per-call token/latency accounting.

    A responder exposing `arespond_metered` (OllamaResponder) returns the provider's REAL counts. Any
    other responder (the DeterministicResponder stand-in, a custom seam) has no native accounting, so
    usage is DERIVED deterministically — word-count token estimates and wall_ms=0: stable enough to
    keep a CI record byte-identical, and honest that it is an estimate, not provider truth (the model
    field carries the responder's identity so a reader can tell the two apart). The text is obtained
    through the same `call_responder` path, preserving its concurrency/cancellation discipline."""
    ametered = getattr(responder, "arespond_metered", None)
    if callable(ametered):
        if system and _has_system_channel(responder):
            text, usage = await ametered(prompt, system=system)
        else:
            text, usage = await ametered(joined_prompt(system, prompt))
        return str(text), usage
    text = await call_responder(responder, prompt, system=system)
    model = str(getattr(responder, "_model", type(responder).__name__))
    usage = ModelUsage(
        model=model,
        prompt_tokens=len(joined_prompt(system, prompt).split()),
        completion_tokens=len(text.split()),
        wall_ms=0,
        estimated=True,  # word-count stand-in, NOT provider truth — marked in the data
    )
    return text, usage
