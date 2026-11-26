# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The dual-mode model seam for the reference topologies (product §8).

Every reference topology is dual-mode: a CI mode with DETERMINISTIC stand-in Producers
(proves the wiring, runs every commit, no network) and a WALKTHROUGH mode with real local
LLMs (proves the claim — adjudication in R-1, overlap in R-3). The seam is a `Responder`:
`respond(prompt) -> str`. Topologies are written against the Responder, not against any
model; the mode is chosen by which Responder the run is handed.

  - DeterministicResponder — canned, seed-derived answers; pure, no I/O. The CI mode. The
    spec is explicit that CI mode alone "sanitizes away the thing each topology exists to
    demonstrate", so CI mode proves WIRING only and never masquerades as the demonstration.
  - OllamaResponder — a real call to Ollama's native /api/chat (http://localhost:11434 by
    default) over httpx (the `openai-compat` optional extra; the kernel imports none of it —
    httpx is imported lazily here). Sets think=False + num_ctx + retry, the things a real model
    actually needs to work (a naive single-shot call silently breaks reasoning models and
    long transcripts). The WALKTHROUGH mode.

Model reach: the R-1..R-3 walkthroughs pin small local models (llama3.2:1b members;
huihui_ai/qwen2.5-coder-abliterate:7b adjudicator/writer) so the documented demonstrations run
on any Ollama box. Beyond the walkthroughs, every Ollama model is a legitimate driver — local
or `:cloud` tags alike (the 2026-06-27 correction: all models are on the free tier here, so
there is no local-vs-cloud cost tier; the only distinction that matters is sample size) — and
`CliResponder` extends the seam to any command-line model or agent.
"""

from __future__ import annotations

import asyncio
import hashlib
import os
from collections.abc import AsyncIterator
from pathlib import Path
from typing import Any, Protocol, runtime_checkable

from msgspec import Struct

# The Responder Protocol lives among the structural protocols (substrate.protocols) and is public
# as substrate.api.Responder; re-exported here (and via the substrate.reference back-compat module)
# so `from substrate.adapters import Responder` and legacy `...reference._models` imports both work.
from ..protocols import Responder

__all__ = [
    "Responder",
    "MeteredResponder",
    "ToolCallingResponder",
    "StreamingResponder",
    "DriverMetadata",
    "ModelIntrospection",
    "DeterministicResponder",
    "OllamaResponder",
    "CliResponder",
    "call_responder",
    "ModelUsage",
    "ModelRequest",
    "ModelResponse",
    "call_responder_metered",
    "joined_prompt",
    "ContextTokensUnknown",
    "DriverIntrospectionUnavailable",
    "ollama_base_url",
]


class DriverIntrospectionUnavailable(Exception):
    """The driver's introspection endpoint could not be reached.

    Sprint 208, sprint 207.5 bridge row: `OllamaResponder.context_tokens()` raises
    this on connection refused (daemon down), malformed body, or timeout. Callers
    fall back to the `~/.substrate/config.toml` `[driver.<name>].context_tokens`
    value; the daemon logs the failure but does not halt the session open.
    """


class ContextTokensUnknown(Exception):
    """The driver responded but declared no context length the caller can read.

    For Ollama: `/api/show` returned `model_info` with no `*.context_length` key.
    Callers treat this as an authoritative "unknown" and fall back to the config
    table; the daemon may print a stderr note naming the driver.
    """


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
    """One model call's input, as a value (stage 6, card 395 — Branch by Abstraction over the model
    seam). `system` is a FIELD, not a `system=` kwarg a caller probes for via `_has_system_channel`:
    a responder with a system channel reads `request.system` natively, one without folds it into the
    prompt with `joined_prompt`. Frozen and RFC-8785-encodable like the rest of the seam's records;
    it holds no run state. The abstraction added beside the old `call_responder` / getattr-probe path,
    which this card does not touch."""

    prompt: str
    system: str = ""


class ModelResponse(Struct, frozen=True):
    """One model call's output, as a value: the answer text plus its `ModelUsage` (stage 6, card
    395 — the merge). Every `respond_to` returns usage, so a caller never branches between a metered
    and an unmetered path. Frozen; `usage` is the same `ModelUsage` the old metered path emits."""

    text: str
    usage: ModelUsage


class MeteredResponder(Protocol):
    """The narrow metered-capability seam (stage 6, card 396): one always-metered async call,
    `respond_to(request) -> ModelResponse`, and nothing else. A responder declares the capability by
    SHAPE — it defines the method — so a wrapper that forwards (EnsembleResponder, RateLimitedResponder)
    reaches a backend's `respond_to` through a typed Protocol rather than a `getattr` probe or a
    `cast`. Deliberately NOT `runtime_checkable`: an adapter announces its capabilities at
    construction, not through an `isinstance` probe at the call site, and the base `Responder` stays
    unwidened until card 398. Homed here in `adapters` beside `ModelRequest` / `ModelResponse`, not in
    `protocols.py`, which sits BELOW `adapters` in the import layering and so may not name these types
    (the recorded layer decision, 2026-11-26 agent-resolved)."""

    async def respond_to(self, request: ModelRequest) -> ModelResponse: ...


class _MeteredSeam(Responder, MeteredResponder, Protocol):
    """A backend that exposes BOTH the base `respond` seam and the metered `respond_to` seam — the
    intersection `EnsembleResponder` and `RateLimitedResponder` hold once their backends gained
    `respond_to` (card 396). They type their wrapped responder with this so the pre-existing sync /
    `arespond` paths keep their statically-typed `respond` access AND `respond_to` forwards directly
    (no `getattr`, no `cast`). Interim by design: when card 398 folds `respond_to` onto the base
    `Responder`, every `_MeteredSeam` annotation collapses back to `Responder`. Not exported — a
    typing aid internal to the adapter layer."""


@runtime_checkable
class ToolCallingResponder(Protocol):
    """A responder that calls native function tools (stage 6, card 400). The session and `tool_loop`
    probe for it with `callable(getattr(driver, "achat_tools", None))` and `achat_tools_metered`
    (session `__init__.py:550,746`, `tool_loop/__init__.py:229`); this Protocol names that surface so
    the later cards replace the probe with `isinstance` narrowing. `OllamaResponder` carries both
    methods (`models.py:461,473`); `DeterministicResponder` and `CliResponder` carry neither, so
    `isinstance` tells the native-tool path from the text-convention path. `runtime_checkable` is
    sound because both methods are always async — presence is the whole test, and the design's
    sync/async caveat bites only on `respond`, not these. Declared in `adapters` beside `ModelUsage`;
    `protocols.py` sits below `adapters` and may not name `ModelUsage` (the recorded layer decision)."""

    async def achat_tools(
        self, prompt: str, tools: list[dict[str, object]], *, system: str = ""
    ) -> dict[str, object]: ...

    async def achat_tools_metered(
        self, prompt: str, tools: list[dict[str, object]], *, system: str = ""
    ) -> tuple[dict[str, object], ModelUsage]: ...


@runtime_checkable
class StreamingResponder(Protocol):
    """A harness CLI that prints its own event stream (stage 6, card 400). The session's `_streams`
    probe reads `callable(getattr(driver, "astream", None)) and bool(getattr(driver, "stream_format",
    None))` (`__init__.py:855`), and `stream_format` again keys the Claude-stream check (`:1207`).
    `CliResponder` carries all three — `astream` (`models.py:689`, an async generator, so the Protocol
    names a plain method returning `AsyncIterator`, not a coroutine), the `stream_format` property
    (`str | None`, the real type `parser_for` keys on), and the `system_channel` property (`bool`,
    whether `astream` takes system text natively; a read-only property, so the Protocol names it a
    property, matching `stream_format`). `OllamaResponder` carries none, so `isinstance` separates the
    harness-stream path from the single-shot path. The session's streaming path reads
    `driver.system_channel` under the `_streams` narrow in place of the old `getattr` probe (card 405)."""

    @property
    def stream_format(self) -> str | None: ...

    @property
    def system_channel(self) -> bool: ...

    def astream(self, prompt: str, *, system: str = "") -> AsyncIterator[Any]: ...


@runtime_checkable
class DriverMetadata(Protocol):
    """The record-tagging metadata a CLI driver exposes (stage 6, card 400): `name` (the model id the
    usage event tags, session `__init__.py:757,974`) and `command` (the argv the turn record tags,
    session `:1431`, `transcript.py:147`). `CliResponder` carries both — `name` (a plain `str` attr)
    and the `command` property (`tuple[str, ...]`, `models.py:554,584`). A later card replaces those
    `getattr(driver, "name"|"command", default)` reads with `isinstance` narrowing and typed access.

    Scoped to `name` + `command` on the grounds (recorded 2026-11-26): the card listed `context_tokens`
    and `_model` here too, but those live on `OllamaResponder` (`models.py:266,483`), which has neither
    `name` nor `command`, while `CliResponder` has neither `context_tokens` nor `_model`. A single
    `@runtime_checkable` Protocol means "has every member", so a four-member `DriverMetadata` would be
    satisfied by no concrete driver and narrow no probe — and the card's own observation test ("a
    driver with name/command satisfies DriverMetadata") pins the faithful surface to these two. The
    `context_tokens`/`_model` reads in `transcript.py:151,153` are a separate introspection probe
    (`context_tokens` is already a typed method; `_model` stays private and this card adds no public
    alias — no behavior change) that a later card narrows with its own Protocol."""

    name: str

    @property
    def command(self) -> tuple[str, ...]: ...


@runtime_checkable
class ModelIntrospection(Protocol):
    """The model-introspection a responder exposes for context sizing and record tagging (stage 6,
    card 402): `context_tokens()` — the driver's advertised context window in tokens, raising
    `DriverIntrospectionUnavailable` (daemon unreachable / malformed body / timeout) or
    `ContextTokensUnknown` (the driver advertised no length) when it cannot answer — and `model`, the
    model id the turn record tags. `OllamaResponder` carries both: `context_tokens` (`models.py`, the
    live `/api/show` probe) and a public `model` property over its private `_model`.
    `DeterministicResponder` and `CliResponder` carry neither, so `isinstance` separates the
    live-probe context path from the config-fallback path and the `_model` tag from `driver_name`.

    Homed in `adapters` beside `DriverMetadata`, NOT in `protocols.py`, which sits below `adapters` in
    the import layering and so may not name these types (the recorded layer decision). Separate from
    `DriverMetadata` (`name` + `command`) because the two surfaces live on different concrete drivers:
    `OllamaResponder` has `context_tokens`/`model` but no `name`/`command`, while `CliResponder` has
    `name`/`command` but no `context_tokens`/`model` — one four-member Protocol would be satisfied by
    neither and narrow no probe. `model` is exposed as a public property rather than naming the private
    `_model` in a Protocol — the cleaner, declared-metadata form the design wants (recorded 2026-11-26
    agent-resolved)."""

    @property
    def model(self) -> str: ...

    def context_tokens(self) -> int: ...


class DeterministicResponder:
    """A pure, seeded stand-in (CI mode). Same prompt + seed => same answer, no network — so
    the topology's WIRING is exercised reproducibly and replay/D-8 hold. It does NOT pretend
    to reason; it returns a stable canned answer derived from (seed, prompt, optional menu).
    The spec requires CI mode to never masquerade as the real demonstration; this responder is
    deliberately trivial so no one mistakes its output for model output."""

    def __init__(self, seed: int = 0, menu: list[str] | None = None) -> None:
        self._seed = seed
        self._menu = menu

    def respond(self, prompt: str) -> str:
        h = hashlib.sha256(f"{self._seed}:{prompt}".encode()).hexdigest()
        if self._menu:
            return self._menu[int(h[:8], 16) % len(self._menu)]
        return f"stub[{self._seed}]:{h[:12]}"

    async def arespond(self, prompt: str) -> str:
        """Async sibling of `respond` — pure delegation. Every Responder must
        expose both surfaces per the protocol (sprint 244); the async path is
        the one the session model producer awaits so cancel_producer has a
        window during a slow real driver's call. DeterministicResponder is
        already fast + synchronous; arespond just wraps respond, keeping the
        byte-identical CI record contract."""
        return self.respond(prompt)

    async def respond_to(self, request: ModelRequest) -> ModelResponse:
        """The stage-6 metered seam (card 395). Returns a `ModelResponse` byte-identical to what
        `call_responder_metered` produces for the same prompt/system: this responder has no system
        channel, so the system text folds into the prompt via `joined_prompt`, the word-count
        `ModelUsage` is derived by the same rule (prompt/completion = `len(.split())`, `wall_ms=0`,
        `estimated=True`, model = this responder's identity). Runs synchronously INLINE — awaits
        nothing — so concurrent CI stand-ins still complete in a fixed order and the record stays
        byte-identical (N-DET-1 / conformance check 9). Added beside `call_responder_metered`, which
        this card leaves unchanged."""
        joined = joined_prompt(request.system, request.prompt)
        text = self.respond(joined)
        usage = ModelUsage(
            model=str(getattr(self, "_model", type(self).__name__)),
            prompt_tokens=len(joined.split()),
            completion_tokens=len(text.split()),
            wall_ms=0,
            estimated=True,  # word-count stand-in, not provider truth — marked in the data
        )
        return ModelResponse(text=text, usage=usage)


# Output cap for an OllamaResponder request when the caller sets none (UI sprint 101): the
# request's own context window, `num_ctx`. No reply can outgrow the context, so this is the
# physical bound, not a guess at how long a model should work. Sprint 097 used 16,384, half the
# default context; Ollama counts a thinking model's reasoning against num_predict (ollama issues
# #16583, #17561), so a reasoning model that thought hard hit the cap and failed the turn with
# done_reason "length" and no answer. A looping small model still stops when the window fills.
#
# A cloud tag (`glm-5.2:cloud`, `qwen3-coder:480b-cloud`) gets no default cap: the provider runs the
# model and enforces its own output limit, which /api/show does not report and which sits below the
# context window. 2026-10-08: glm-5.2:cloud advertises a 1,048,576-token context, the console set
# num_ctx to 262,144, and the cloud refused num_predict=262144 with 400 "exceeds model's maximum
# output tokens (131072)" on every turn. With num_predict omitted the same model ran 9,409 tokens
# and stopped on its own; the cloud refuses num_predict=-1 ("max_tokens must be positive").


def is_ollama_cloud_model(model: str) -> bool:
    """True for an Ollama cloud tag: the tag after `:` is `cloud` or ends in `-cloud`."""
    name, _, tag = model.rpartition(":")
    return bool(name) and (tag == "cloud" or tag.endswith("-cloud"))


def ollama_base_url(base_url: str | None = None) -> str:
    """The Ollama server's base URL: `base_url`, else `OLLAMA_BASE_URL`, else localhost:11434.

    `OLLAMA_BASE_URL` lets a run reach Ollama across a boundary (the container test arena points it
    at host.docker.internal) without touching call sites. A trailing `/v1` from the old
    OpenAI-compat default is dropped; the native routes are `<base>/api/...`. The console's model
    listing and capability probe call this too, so one setting moves every Ollama call (lens
    audit F304).
    """
    base = (base_url or os.environ.get("OLLAMA_BASE_URL") or "http://localhost:11434").rstrip("/")
    return base[:-3] if base.endswith("/v1") else base


class OllamaResponder:
    """A real local-LLM responder over Ollama's native `/api/chat` (walkthrough mode).

    Rebuilt to the standard a precursor orchestrator proved is REQUIRED to make open-source models
    actually work — a naive single-shot OpenAI-compat call is a toy that fails on real models:

      - `think=False`: thinking-capable models (deepseek-r1, qwen3, kimi, gpt-oss, most cloud
        reasoning models) otherwise route their whole output budget into a hidden `thinking` field
        and return EMPTY `content`. Without this every reasoning model is silently broken.
      - explicit `num_ctx`: Ollama defaults the context window to **2048** regardless of the model's
        real capacity, so a long input (a growing conversation transcript) is truncated to its tail
        and the model parrots the last turn. Set it to the model's actual window.
      - retry with backoff: a daemon hiccup or a cloud-tier 503 must not crash a whole run.

    Native `/api/chat` (not the OpenAI-compat `/v1`) because that endpoint is where `num_ctx` and
    `think` live. httpx is imported lazily (the `openai-compat` extra), so importing this module
    never requires httpx in CI. temperature defaults to 0 for as-reproducible-as-a-real-model-gets
    walkthroughs. Local Ollama needs no auth; set `api_key` for direct api.ollama.com cloud access
    (local `:cloud` tags route through the daemon with no key once `ollama signin` has run)."""

    def __init__(
        self,
        model: str,
        *,
        base_url: str | None = None,
        api_key: str | None = None,
        temperature: float = 0.0,
        max_tokens: int = 0,  # 0 = num_ctx locally; a cloud tag leaves the cap to the provider
        num_ctx: int = 32768,
        think: bool = False,
        timeout: float | None = None,
        max_retries: int = 3,
        system: str | None = None,
    ) -> None:
        self._endpoint = f"{ollama_base_url(base_url)}/api/chat"
        self._model = model
        self._api_key = api_key
        self._temperature = temperature
        # Ollama's own default is NumPredict=-1, unlimited (ollama api/types.go DefaultOptions).
        # Uncapped, a looping small model generates until the read timeout: 2026-10-01,
        # llama3.2:1b on a 117-byte prompt took 3 x 300 s ReadTimeout. Every request is capped;
        # a reply that hits the cap fails loud in _content. A cloud model's cap is the provider's.
        self._max_tokens: int | None
        if max_tokens > 0:
            self._max_tokens = max_tokens
        elif is_ollama_cloud_model(model):
            self._max_tokens = None
        else:
            self._max_tokens = num_ctx
        self._num_ctx = num_ctx
        self._think = think
        # UI sprint 101: no default limit on how long the model works. num_predict above ends every
        # generation; `timeout` (driver_params) caps reading the reply only when set. Connecting to
        # Ollama still fails after 10 s.
        self._timeout = timeout
        self._max_retries = max_retries
        self._system = system

    # Session vocabulary v0.4 (§ P.3): this responder has a system channel, so callers pass the
    # system text as `system=` rather than prefixing it to the prompt.
    system_channel = True

    @property
    def model(self) -> str:
        """The model id this responder drives (card 402): the public read of the private `_model`
        the turn record tags. Declared on `ModelIntrospection` so the metadata probes reach it by
        `isinstance` narrowing rather than a `getattr(responder, "_model", ...)` reach into a private
        member. Read-only; `__init__` is the single writer of `_model`."""
        return self._model

    def _request(
        self, prompt: str, tools: list[dict[str, object]] | None = None, system: str = ""
    ) -> tuple[dict[str, str], dict[str, object]]:
        messages: list[dict[str, str]] = []
        system_text = system or self._system
        if system_text:
            messages.append({"role": "system", "content": system_text})
        messages.append({"role": "user", "content": prompt})
        options: dict[str, object] = {"num_ctx": self._num_ctx, "temperature": self._temperature}
        if self._max_tokens is not None:
            options["num_predict"] = self._max_tokens
        payload: dict[str, object] = {
            "model": self._model,
            "messages": messages,
            "stream": False,
            "think": self._think,  # force useful output into `content`, not a hidden thinking field
            "options": options,
        }
        if tools:  # native function-tool calling (Ollama /api/chat `tools`)
            payload["tools"] = tools
        headers = {"Content-Type": "application/json"}
        if self._api_key:
            headers["Authorization"] = f"Bearer {self._api_key}"
        return headers, payload

    def _content(self, data: dict[str, object]) -> str:
        if data.get("done_reason") == "length":
            cap = (
                f"the {self._max_tokens}-token cap (num_predict)"
                if self._max_tokens is not None
                else "the provider's output limit"
            )
            raise RuntimeError(
                f"OllamaResponder({self._model}) reply hit {cap}; "
                "the output is truncated. Raise max_tokens or ask for less."
            )
        message = data.get("message")
        text = message.get("content", "") if isinstance(message, dict) else ""
        return str(text).strip()

    @staticmethod
    def _usage(data: dict[str, object], model: str) -> ModelUsage:
        """Read Ollama's native /api/chat accounting off the response — the fields `_content` used to
        discard. prompt_eval_count = prompt tokens, eval_count = generated tokens. wall_ms is the
        INFERENCE latency (prompt_eval_duration + eval_duration, ns -> ms) — NOT total_duration, which
        folds in load_duration (seconds of VRAM load on a cold call) and would confound a
        latency comparison by cache state. Falls back to total_duration only if the
        eval phases are absent. Missing or odd-typed fields degrade to 0, never raise."""

        def _i(key: str) -> int:
            v = data.get(key)
            return int(v) if isinstance(v, (int, float)) else 0

        eval_ns = _i("prompt_eval_duration") + _i("eval_duration")
        wall_ns = eval_ns if eval_ns > 0 else _i("total_duration")
        return ModelUsage(
            model=model,
            prompt_tokens=_i("prompt_eval_count"),
            completion_tokens=_i("eval_count"),
            wall_ms=wall_ns // 1_000_000,
            estimated=False,  # provider truth
        )

    def _chat(self, prompt: str, system: str = "") -> dict[str, object]:
        """One POST to /api/chat with simple geometric retry, returning the parsed response dict.
        `max_retries` attempts, 1s/2s/4s backoff, then raise. Rate limits are a real error —
        halting the sweep is the honest response. The 8-attempt 429 marathon (2026-08-09) was a
        compensation for wrong concurrency; it hid systemic failure as slow progress. Reverted.

        2026-08-09 diagnostics fix: on an HTTPStatusError, capture the response body in the
        raised RuntimeError. Pre-fix the error carried only `Client error '400 Bad Request' for
        url` — Ollama's actual reason (unsupported model tag, context overflow, malformed
        payload) was thrown away. On pass 1 that hid the SYSTEMIC bug that every drafter call to
        the ensemble cloud tags was returning 400 with a specific body reason, silently."""
        import time

        import httpx  # lazy: the openai-compat optional extra; kernel/CI need not have it

        headers, payload = self._request(prompt, system=system)
        last_exc: Exception | None = None
        last_body: str = ""
        for attempt in range(self._max_retries):
            try:
                resp = httpx.post(
                    self._endpoint,
                    headers=headers,
                    json=payload,
                    timeout=httpx.Timeout(self._timeout, connect=10.0),
                )
                if resp.status_code >= 400:
                    last_body = resp.text[:400]
                resp.raise_for_status()
                data: dict[str, object] = resp.json()
                return data
            except httpx.HTTPError as exc:
                last_exc = exc
                if attempt < self._max_retries - 1:
                    time.sleep(1.0 * (2**attempt))
        body_note = f" body={last_body!r}" if last_body else ""
        raise RuntimeError(
            f"OllamaResponder({self._model}) failed after {self._max_retries} attempts: "
            f"{last_exc!r}{body_note}"
        )

    async def _achat(
        self, prompt: str, tools: list[dict[str, object]] | None = None, system: str = ""
    ) -> dict[str, object]:
        """Async sibling of `_chat`. Same simple geometric retry (2026-08-09 halt-on-error
        rewrite): `max_retries` attempts, 1s/2s/4s backoff, then raise. Rate-limit halting is the
        honest response. Same response-body capture as `_chat` (see its docstring)."""
        import asyncio as _asyncio

        import httpx

        headers, payload = self._request(prompt, tools, system)
        last_exc: Exception | None = None
        last_body: str = ""
        for attempt in range(self._max_retries):
            try:
                async with httpx.AsyncClient(
                    timeout=httpx.Timeout(self._timeout, connect=10.0)
                ) as client:
                    resp = await client.post(self._endpoint, headers=headers, json=payload)
                if resp.status_code >= 400:
                    last_body = resp.text[:400]
                resp.raise_for_status()
                data: dict[str, object] = resp.json()
                return data
            except httpx.HTTPError as exc:
                last_exc = exc
                if attempt < self._max_retries - 1:
                    await _asyncio.sleep(1.0 * (2**attempt))
        body_note = f" body={last_body!r}" if last_body else ""
        raise RuntimeError(
            f"OllamaResponder({self._model}) failed after {self._max_retries} attempts: "
            f"{last_exc!r}{body_note}"
        )

    def respond(self, prompt: str, *, system: str = "") -> str:
        """Synchronous call (the Responder protocol + non-async callers). For use INSIDE an async
        Producer, prefer `call_responder`, which routes through `arespond` so the call is cancellable
        rather than orphaning a worker thread on cancel-others / finalise."""
        return self._content(self._chat(prompt, system))

    def respond_metered(self, prompt: str, *, system: str = "") -> tuple[str, ModelUsage]:
        """`respond`, plus the provider's own token/latency accounting as a ModelUsage — the
        measurement that `_content` alone throws away."""
        data = self._chat(prompt, system)
        return self._content(data), self._usage(data, self._model)

    async def arespond(self, prompt: str, *, system: str = "") -> str:
        """Async, cancellable call (see `_achat`) — the path `call_responder` prefers."""
        return self._content(await self._achat(prompt, system=system))

    async def arespond_metered(self, prompt: str, *, system: str = "") -> tuple[str, ModelUsage]:
        """Async sibling of `respond_metered`: the cancellable call plus ModelUsage accounting."""
        data = await self._achat(prompt, system=system)
        return self._content(data), self._usage(data, self._model)

    async def respond_to(self, request: ModelRequest) -> ModelResponse:
        """The stage-6 metered seam (card 395). This responder has a system channel, so the system
        text rides in `request.system` natively (no `joined_prompt` fold), and the call awaits
        `arespond_metered` — the cancellable `/api/chat` call with the provider's REAL `ModelUsage`.
        The same `(text, usage)` pair `call_responder_metered` returns for this responder, wrapped as
        a `ModelResponse`. Added beside `call_responder_metered`, which this card leaves unchanged."""
        text, usage = await self.arespond_metered(request.prompt, system=request.system)
        return ModelResponse(text=text, usage=usage)

    async def achat_tools(
        self, prompt: str, tools: list[dict[str, object]], *, system: str = ""
    ) -> dict[str, object]:
        """Async tools-chat: hand the model the function `tools` and return the raw `message` dict
        (its `content` + any `tool_calls`) for the caller to parse. Native tool-calling where the
        model supports it (llama3.2 returns `tool_calls`); models that instead emit the call as JSON
        in `content` (qwen2.5-coder) are handled by the caller's `parse_tool_call`. Cancellable like
        `arespond` (routes through `_achat`)."""
        data = await self._achat(prompt, tools, system)
        msg = data.get("message")
        return msg if isinstance(msg, dict) else {"content": "", "tool_calls": []}

    async def achat_tools_metered(
        self, prompt: str, tools: list[dict[str, object]], *, system: str = ""
    ) -> tuple[dict[str, object], ModelUsage]:
        """`achat_tools`, plus Ollama's own token and latency accounting for the call (K262: every
        model call records its usage, a call that picks a tool included)."""
        data = await self._achat(prompt, tools, system)
        msg = data.get("message")
        message = msg if isinstance(msg, dict) else {"content": "", "tool_calls": []}
        return message, self._usage(data, self._model)

    def context_tokens(self) -> int:
        """Return the driver's advertised context window in tokens.

        Reads `POST <base>/api/show` with the responder's own model tag, then
        iterates `model_info` for the first key ending in `.context_length`.
        Bridge mapping: `substrate/process/WORKING_AGREEMENT.md` §"Ollama /api/show"
        (verified 2026-08-25). Family names — `llama.context_length`,
        `qwen2.context_length`, `deepseek4.context_length` — differ per model
        family, so the read never hardcodes a prefix. Raises `ContextTokensUnknown`
        when the response carries no matching key; raises `DriverIntrospectionUnavailable`
        when the daemon is unreachable, the body is malformed, or the request
        times out.
        """
        import httpx  # lazy: matches the /api/chat call site

        base = self._endpoint[: -len("/api/chat")]
        show_url = f"{base}/api/show"
        try:
            # metadata lookup, not model work: bounded
            resp = httpx.post(
                show_url, json={"name": self._model}, timeout=httpx.Timeout(30.0, connect=10.0)
            )
            resp.raise_for_status()
            data = resp.json()
        except httpx.HTTPError as exc:
            raise DriverIntrospectionUnavailable(
                f"OllamaResponder.context_tokens: /api/show failed for {self._model!r}: {exc}"
            ) from exc
        except ValueError as exc:
            raise DriverIntrospectionUnavailable(
                f"OllamaResponder.context_tokens: /api/show returned unparseable body: {exc}"
            ) from exc
        model_info = data.get("model_info") if isinstance(data, dict) else None
        if not isinstance(model_info, dict):
            raise ContextTokensUnknown(
                f"OllamaResponder.context_tokens: {self._model!r} response has no model_info dict"
            )
        for key, value in model_info.items():
            if key.endswith(".context_length") and isinstance(value, int) and value > 0:
                return value
        raise ContextTokensUnknown(
            f"OllamaResponder.context_tokens: {self._model!r} model_info has no *.context_length key"
        )


class CliResponder:
    """A Responder backed by ANY command-line model or agent — Claude Code (`claude -p`), Gemini
    (`gemini -p`), or any CLI that takes a prompt and prints a reply. `respond(prompt)` runs the
    command with the prompt appended as the final argument (claude/gemini/ollama all accept this),
    captures stdout as the reply, and fails LOUD on a non-zero exit or empty output — never a silent
    stub. It has no native tool-calling, so Substrate's tool loop drives the tools via the text
    convention (describe the tools, parse the model's JSON tool call): even a plain prompt->text CLI
    becomes a tool-using agent ON substrate. `arespond` uses an async subprocess so the call is
    cancellable and Producers overlap, matching OllamaResponder's concurrency contract."""

    def __init__(
        self,
        command: list[str],
        *,
        timeout: float | None = None,
        name: str | None = None,
        cwd: Path | str | None = None,
        system_flag: list[str] | None = None,
        env: dict[str, str] | None = None,
        stream_format: str | None = None,
        stream_flags: list[str] | None = None,
    ) -> None:
        if not command:
            raise ValueError("CliResponder needs a non-empty command, e.g. ['claude', '-p']")
        self._command = list(command)
        self._timeout = timeout
        self.name = name or command[0]
        # The directory the CLI runs in: a session's workspace (UI sprint 114). A CLI agent reads
        # and writes relative to it; with none set it runs wherever the caller runs, which for the
        # daemon is the app bundle or the kernel repo.
        self._cwd = cwd
        # Session vocabulary v0.4 (§ P.3): the flag that carries system text, from the driver's
        # profile (`["--system-prompt"]` for claude). None: the CLI has no system channel, and
        # callers prefix the system text to the prompt.
        self._system_flag = list(system_flag) if system_flag is not None else None
        # Variables the driver profile sets for the subprocess, over the daemon's own environment
        # (U120: `CLAUDE_CODE_DISABLE_GIT_INSTRUCTIONS=1` for claude).
        self._env = dict(env) if env else None
        # Sprint K283 (session vocabulary § Q): a harness CLI asked for its event stream. With a
        # format set, every call runs with `stream_flags` and reads the stream line by line, so the
        # harness's own tool calls reach the record; `harness_streams.py` holds one parser per
        # format.
        if stream_format is not None:
            from .harness_streams import STREAM_FORMATS

            if stream_format not in STREAM_FORMATS:
                raise ValueError(f"unknown stream format {stream_format!r}")
        self._stream_format = stream_format
        self._stream_flags = list(stream_flags or [])

    @property
    def stream_format(self) -> str | None:
        """The harness stream this CLI prints, or None for plain text."""
        return self._stream_format

    @property
    def command(self) -> tuple[str, ...]:
        """The argv before the system text and prompt (session vocabulary § P.8)."""
        return tuple(self._command)

    def _subprocess_env(self) -> dict[str, str] | None:
        if self._env is None:
            return None
        import os

        return {**os.environ, **self._env}

    @property
    def system_channel(self) -> bool:
        """Whether this CLI takes system text through its own flag."""
        return self._system_flag is not None

    def at(self, cwd: Path | str) -> CliResponder:
        """The same CLI, run in `cwd`. A new instance: a cached responder keeps its own directory
        (UI sprint 115, a delegated child runs in its own workspace)."""
        return CliResponder(
            self._command,
            timeout=self._timeout,
            name=self.name,
            cwd=cwd,
            system_flag=self._system_flag,
            env=self._env,
            stream_format=self._stream_format,
            stream_flags=self._stream_flags,
        )

    def _spawnable(self, argv: list[str]) -> list[str]:
        """`argv`, once its program and working folder are known to exist (kernel sprint 297). A
        missing one otherwise surfaces as the spawn's bare `FileNotFoundError`, which a record
        renders without the path and which never says which of the two was missing."""
        import errno
        import shutil

        # The three-argument form keeps errno and `filename`; str() reads "[Errno 2] <text>: '<path>'".
        if self._cwd is not None and not Path(self._cwd).is_dir():
            raise FileNotFoundError(
                errno.ENOENT,
                f"CliResponder({self.name}): working folder does not exist (the session's workspace)",
                str(self._cwd),
            )
        program = argv[0]
        env = self._subprocess_env() or os.environ
        if os.sep not in program and shutil.which(program, path=env.get("PATH")) is None:
            raise FileNotFoundError(
                errno.ENOENT, f"CliResponder({self.name}): program not found on PATH", program
            )
        return argv

    def _call(self, prompt: str, system: str) -> tuple[list[str], str]:
        """One call's command line and the text for its standard input. The prompt goes on
        standard input, which `claude -p`, `codex exec` and `cursor-agent -p` all read when no
        prompt is on the command line (K348; before, it was the last argument, and macOS refuses an
        argument list past ARG_MAX, 1,048,576 bytes shared with the environment). With a flag, the
        system text goes through it, empty or not, so the CLI never falls back to a system prompt
        of its own (`claude --system-prompt ""` leaves Claude with none, measured 2026-10-10);
        without one, it heads the prompt. A streaming CLI's flags follow its command."""
        base = [*self._command, *self._stream_flags]
        if self._system_flag is not None:
            return [*base, *self._system_flag, system], prompt
        return base, (f"{system}\n\n{prompt}" if system else prompt)

    def _reply_from_stream(self, stdout: str) -> str:
        """A streaming CLI's reply, read from its whole stdout at once (the sync path)."""
        from .harness_streams import parser_for

        if self._stream_format is None:
            raise RuntimeError(f"CliResponder({self.name}) has no stream format")
        parser = parser_for(self._stream_format)
        for line in stdout.splitlines():
            parser.feed(line)
        if not parser.final_text:
            raise RuntimeError(f"CliResponder({self.name}) produced no reply in its stream")
        return parser.final_text

    def respond(self, prompt: str, *, system: str = "") -> str:
        import subprocess

        argv, stdin_text = self._call(prompt, system)
        proc = subprocess.run(  # noqa: S603 — an explicit, operator-chosen agent CLI driver
            self._spawnable(argv),
            input=stdin_text,  # the prompt, then end of input (K348)
            capture_output=True,
            text=True,
            timeout=self._timeout,
            cwd=self._cwd,
            env=self._subprocess_env(),
        )
        if proc.returncode != 0:
            raise RuntimeError(
                f"CliResponder({self.name}) exit {proc.returncode}: "
                f"{(proc.stderr.strip() or proc.stdout.strip())[:300]}"
            )
        out = proc.stdout.strip()
        if not out:
            raise RuntimeError(
                f"CliResponder({self.name}) produced no output (stderr: {proc.stderr.strip()[:200]})"
            )
        if self._stream_format is not None:
            return self._reply_from_stream(out)
        return out

    async def astream(self, prompt: str, *, system: str = "") -> AsyncIterator[Any]:
        """One call of a streaming CLI, item by item: each tool call and result as the harness
        reports it, its token counts, and last its reply (`harness_streams.StreamReply`).
        Cancellable like `arespond`: a cancel kills the CLI's process group."""
        import asyncio as _asyncio
        import os as _os
        import signal as _signal

        from .harness_streams import StreamReply, parser_for

        if self._stream_format is None:
            raise RuntimeError(f"CliResponder({self.name}) has no stream format")
        parser = parser_for(self._stream_format)
        argv, stdin_text = self._call(prompt, system)
        proc = await _asyncio.create_subprocess_exec(
            *self._spawnable(argv),
            stdin=_asyncio.subprocess.PIPE,  # the prompt, written below (K348)
            stdout=_asyncio.subprocess.PIPE,
            stderr=_asyncio.subprocess.PIPE,
            cwd=self._cwd,
            env=self._subprocess_env(),
            start_new_session=True,  # own process group: a kill reaches the agent's children
            limit=16 * 1024 * 1024,  # one stream line can hold a whole file the harness read
        )
        if proc.stdout is None or proc.stderr is None:  # both are PIPE above
            raise RuntimeError(f"CliResponder({self.name}) has no output pipes")
        stderr_task = _asyncio.ensure_future(proc.stderr.read())  # a full stderr pipe would block
        if proc.stdin is not None:
            pipe = proc.stdin

            async def _feed() -> None:
                # Written beside the stdout read, so neither pipe waits on the other.
                try:
                    pipe.write(stdin_text.encode("utf-8"))
                    await pipe.drain()
                except (BrokenPipeError, ConnectionResetError):
                    pass
                finally:
                    pipe.close()

            _asyncio.ensure_future(_feed())
        tail: list[str] = []
        finished = False
        try:
            while True:
                raw = await proc.stdout.readline()
                if not raw:
                    break
                line = raw.decode("utf-8", "replace")
                tail = (tail + [line.strip()])[-5:]
                for item in parser.feed(line):
                    yield item
            await proc.wait()
            stderr = (await stderr_task).decode("utf-8", "replace").strip()
            finished = True
        finally:
            if not finished:
                try:
                    _os.killpg(proc.pid, _signal.SIGKILL)
                except (ProcessLookupError, PermissionError):
                    pass
                stderr_task.cancel()
                try:
                    await proc.wait()
                except _asyncio.CancelledError:
                    pass
        if proc.returncode != 0:
            raise RuntimeError(
                f"CliResponder({self.name}) exit {proc.returncode}: "
                f"{(stderr or ' '.join(tail)).strip()[:300]}"
            )
        if not parser.final_text:
            raise RuntimeError(f"CliResponder({self.name}) produced no reply in its stream")
        yield StreamReply(parser.final_text)

    async def arespond(self, prompt: str, *, system: str = "") -> str:
        """Async, cancellable call over an asyncio subprocess (the path `call_responder` prefers).
        A streaming CLI's reply is the stream's final text."""
        import asyncio as _asyncio

        if self._stream_format is not None:
            from .harness_streams import StreamReply

            async for item in self.astream(prompt, system=system):
                if isinstance(item, StreamReply):
                    return item.text
            raise RuntimeError(f"CliResponder({self.name}) produced no reply in its stream")
        import os as _os
        import signal as _signal

        argv, stdin_text = self._call(prompt, system)
        proc = await _asyncio.create_subprocess_exec(
            *self._spawnable(argv),
            stdin=_asyncio.subprocess.PIPE,  # the prompt, through `communicate` (K348)
            stdout=_asyncio.subprocess.PIPE,
            stderr=_asyncio.subprocess.PIPE,
            cwd=self._cwd,
            env=self._subprocess_env(),
            start_new_session=True,  # own process group: a kill reaches the agent's children
        )
        stdin_bytes = stdin_text.encode("utf-8")

        async def _kill_group() -> None:
            try:
                _os.killpg(proc.pid, _signal.SIGKILL)
            except (ProcessLookupError, PermissionError):
                pass
            # UI sprint 107: reap the child. Unwaited, it stayed a zombie and its pipe transports
            # open until garbage collection (ResourceWarning in the kernel suite).
            try:
                await proc.wait()
            except _asyncio.CancelledError:
                pass

        try:
            stdout, stderr = await _asyncio.wait_for(
                proc.communicate(stdin_bytes), timeout=self._timeout
            )
        except (TimeoutError, _asyncio.TimeoutError):
            await _kill_group()
            raise RuntimeError(
                f"CliResponder({self.name}) timed out after {self._timeout}s"
            ) from None
        except _asyncio.CancelledError:
            # UI sprint 102: the user's interrupt cancels this call. Before, only a timeout
            # killed the process, so an interrupted CLI agent kept running (and editing files)
            # after the turn had parked.
            await _kill_group()
            raise
        if proc.returncode != 0:
            raise RuntimeError(
                f"CliResponder({self.name}) exit {proc.returncode}: "
                # `claude -p` prints some failures ("Not logged in") on stdout, not stderr
                f"{(stderr or stdout).decode('utf-8', 'replace').strip()[:300]}"
            )
        out = stdout.decode("utf-8", "replace").strip()
        if not out:
            raise RuntimeError(f"CliResponder({self.name}) produced no output")
        return out

    async def respond_to(self, request: ModelRequest) -> ModelResponse:
        """The stage-6 metered seam (card 396). `CliResponder` has no provider accounting, so this
        inlines the cancellable CLI call (as card 395 did for `DeterministicResponder`) and derives a
        word-count `ModelUsage` by `call_responder_metered`'s stand-in rule — byte-identical to what
        `call_responder_metered(self, request.prompt, system=request.system)` returns. The text routes
        through `arespond` exactly as `call_responder` does: with a system channel the system text
        rides its own flag (`arespond(prompt, system=system)`), without one it folds into the prompt
        via `joined_prompt`. The stand-in usage counts the SAME strings regardless of which branch
        served the text — `len(joined_prompt(system, prompt).split())` for the prompt, as the metered
        path does — so the two paths agree byte-for-byte. Added beside `call_responder_metered`, which
        this card leaves unchanged."""
        if request.system and self.system_channel:
            text = await self.arespond(request.prompt, system=request.system)
        else:
            text = await self.arespond(joined_prompt(request.system, request.prompt))
        usage = ModelUsage(
            model=str(getattr(self, "_model", type(self).__name__)),
            prompt_tokens=len(joined_prompt(request.system, request.prompt).split()),
            completion_tokens=len(text.split()),
            wall_ms=0,
            estimated=True,  # word-count stand-in, not provider truth — marked in the data
        )
        return ModelResponse(text=text, usage=usage)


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
