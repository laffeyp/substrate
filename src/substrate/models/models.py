# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The dual-mode model seam for the reference topologies (product §8).

Every reference topology is dual-mode: a CI mode with DETERMINISTIC stand-in Producers
(proves the wiring, runs every commit, no network) and a WALKTHROUGH mode with real local
LLMs (proves the claim — adjudication in R-1, overlap in R-3). The seam is a `Responder`:
`respond(request) -> ModelResponse`. Topologies are written against the Responder, not against any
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

import hashlib
import json
import os
from collections.abc import AsyncIterator
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Protocol, runtime_checkable

# The Responder Protocol lives among the structural protocols (substrate.kernel.protocols) and is
# public as substrate.api.Responder; re-exported here so `from substrate.models import Responder`
# works too.
from ..kernel.protocols import Responder

# The model-seam records are homed in `substrate.kernel.event` (the bottom data layer) so the merged
# Responder Protocol can name them and `api` can re-export it; re-exported here so existing
# `from substrate.models import ModelRequest` / `ModelResponse` / `ModelUsage` imports keep working.
from ..kernel.event import ModelRequest, ModelResponse, ModelUsage

__all__ = [
    "Responder",
    "ToolCallingResponder",
    "StreamingResponder",
    "DriverMetadata",
    "ModelIntrospection",
    "DeterministicResponder",
    "OllamaResponder",
    "CliResponder",
    "ModelUsage",
    "ModelRequest",
    "ModelResponse",
    "joined_prompt",
    "ContextTokensUnknown",
    "DriverIntrospectionUnavailable",
    "ollama_base_url",
]


class DriverIntrospectionUnavailable(Exception):
    """The driver's introspection endpoint could not be reached.

    Sprint 208.5 bridge row: `OllamaResponder.context_tokens()` raises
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


# ModelUsage, ModelRequest, ModelResponse moved to `substrate.types` (the bottom data layer) and
# re-exported above — see the import near the top of this module and the comment there.


@runtime_checkable
class ToolCallingResponder(Protocol):
    """A responder that calls native function tools (stage 6). The session and `tool_loop`
    probe for it with `callable(getattr(driver, "achat_tools", None))` and `achat_tools_metered`
    (session `__init__.py:550,746`, `tool_loop/__init__.py:229`); this Protocol names that surface so
    the later cards replace the probe with `isinstance` narrowing. `OllamaResponder` carries both
    methods (`models.py:461,473`); `DeterministicResponder` and `CliResponder` carry neither, so
    `isinstance` tells the native-tool path from the text-convention path. `runtime_checkable` is
    sound because both methods are always async — presence is the whole test, and the design's
    sync/async caveat bites only on `respond`, not these. Declared in `models` beside `ModelUsage`;
    `protocols.py` sits below `models` and may not name `ModelUsage` (the recorded layer decision)."""

    async def achat_tools(
        self, prompt: str, tools: list[dict[str, object]], *, system: str = ""
    ) -> dict[str, object]: ...

    async def achat_tools_metered(
        self, prompt: str, tools: list[dict[str, object]], *, system: str = ""
    ) -> tuple[dict[str, object], ModelUsage]: ...


@runtime_checkable
class StreamingResponder(Protocol):
    """A harness CLI that prints its own event stream (stage 6). The session's `_streams`
    probe reads `callable(getattr(driver, "astream", None)) and bool(getattr(driver, "stream_format",
    None))` (`__init__.py:855`), and `stream_format` again keys the Claude-stream check (`:1207`).
    `CliResponder` carries all three — `astream` (`models.py:689`, an async generator, so the Protocol
    names a plain method returning `AsyncIterator`, not a coroutine), the `stream_format` property
    (`str | None`, the real type `parser_for` keys on), and the `system_channel` property (`bool`,
    whether `astream` takes system text natively; a read-only property, so the Protocol names it a
    property, matching `stream_format`). `OllamaResponder` carries none, so `isinstance` separates the
    harness-stream path from the single-shot path. The session's streaming path reads
    `driver.system_channel` under the `_streams` narrow in place of the old `getattr` probe."""

    @property
    def stream_format(self) -> str | None: ...

    @property
    def system_channel(self) -> bool: ...

    def astream(self, prompt: str, *, system: str = "") -> AsyncIterator[Any]: ...


@runtime_checkable
class DriverMetadata(Protocol):
    """The record-tagging metadata a CLI driver exposes (stage 6): `name` (the model id the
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
    ): `context_tokens()` — the driver's advertised context window in tokens, raising
    `DriverIntrospectionUnavailable` (daemon unreachable / malformed body / timeout) or
    `ContextTokensUnknown` (the driver advertised no length) when it cannot answer — and `model`, the
    model id the turn record tags. `OllamaResponder` carries both: `context_tokens` (`models.py`, the
    live `/api/show` probe) and a public `model` property over its private `_model`.
    `DeterministicResponder` and `CliResponder` carry neither, so `isinstance` separates the
    live-probe context path from the config-fallback path and the `_model` tag from `driver_name`.

    Homed in `models` beside `DriverMetadata`, NOT in `protocols.py`, which sits below `models` in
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


@runtime_checkable
class VisionCapable(Protocol):
    """The vision capability a responder exposes for image-bearing calls (vision-tools):
    `vision_capable()` — True when the driver can read base64 image payloads, False when it cannot,
    raising `ContextTokensUnknown` when it cannot answer. Probed from `/api/show`'s `capabilities`
    list like `context_tokens` (models.py, the live probe). `OllamaResponder` carries it;
    `DeterministicResponder` and `CliResponder` carry neither, so `isinstance` separates the
    vision-capable path from the text-only path.

    Homed in `models` beside `ModelIntrospection`, NOT in `protocols.py`, which sits below
    `models` in the import layering and so may not name these types (the recorded layer decision)."""

    def vision_capable(self) -> bool: ...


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


# Output cap for an OllamaResponder request when the caller sets none (): the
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


@dataclass(frozen=True)
class ToolStreamEvent:
    kind: str
    text: str = ""
    message: dict[str, object] | None = None
    usage: ModelUsage | None = None


def ollama_think_field(reasoning_effort: str | None, think: bool) -> bool | str:
    if reasoning_effort is None:
        return think
    if reasoning_effort == "off":
        return False
    return reasoning_effort


class OllamaResponder:
    """A real local-LLM responder over Ollama's native `/api/chat` (walkthrough mode).

    Rebuilt to the standard a precursor orchestrator proved is REQUIRED to make open-source models
    actually work — a naive single-shot OpenAI-compat call is a toy that fails on real models:

      - `think`: a thinking-capable model (deepseek-r1, qwen3, kimi, gpt-oss, most cloud reasoning
        models) writes its reasoning to a `thinking` field beside `content`. That is real, separate
        output — not a hidden budget and not a bug — and the one-shot call drops it as before.
        `think=False` (the default) asks the provider for none; `think=True` turns it on, and
        `astream_chat` reads the deltas as they arrive. Putting them on the record is not built.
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
        seed: int | None = None,
        reasoning_effort: str | None = None,
    ) -> None:
        self._endpoint = f"{ollama_base_url(base_url)}/api/chat"
        self._model = model
        self._api_key = api_key
        self._temperature = temperature
        # Ollama samples on a random seed unless one is given, so an unseeded call at temperature > 0
        # is not reproducible run to run. A fixed `seed` makes the reply deterministic for a given
        # (model, prompt, options); distinct seeds give distinct-but-reproducible replies — which is
        # how a realmodel test shows independent members disagreeing without riding an RNG.
        self._seed = seed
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
        self._reasoning_effort = reasoning_effort
        # no default limit on how long the model works. num_predict above ends every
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
        """The model id this responder drives: the public read of the private `_model`
        the turn record tags. Declared on `ModelIntrospection` so the metadata probes reach it by
        `isinstance` narrowing rather than a `getattr(responder, "_model", ...)` reach into a private
        member. Read-only; `__init__` is the single writer of `_model`."""
        return self._model

    @property
    def thinking(self) -> bool:
        """Whether this responder asks the provider for its separate `thinking` output (sprint
        554a). The public read of the private `_think` the `/think` switch writes
        through `driver_params.think`. Read-only; `__init__` is the single writer of `_think`."""
        if self._reasoning_effort is not None and self._reasoning_effort != "off":
            return True
        return self._think

    def _request(
        self,
        prompt: str,
        tools: list[dict[str, object]] | None = None,
        system: str = "",
        images: tuple[str, ...] = (),
    ) -> tuple[dict[str, str], dict[str, object]]:
        messages: list[dict[str, object]] = []
        system_text = system or self._system
        if system_text:
            messages.append({"role": "system", "content": system_text})
        messages.append({"role": "user", "content": prompt})
        if images:
            messages[-1] = {"role": "user", "content": prompt, "images": list(images)}
        options: dict[str, object] = {"num_ctx": self._num_ctx, "temperature": self._temperature}
        if self._max_tokens is not None:
            options["num_predict"] = self._max_tokens
        if self._seed is not None:
            options["seed"] = self._seed
        think = ollama_think_field(self._reasoning_effort, self._think)
        payload: dict[str, object] = {
            "model": self._model,
            "messages": messages,
            "stream": False,
            "think": think,  # ask for the model's separate `thinking` output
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

    def _thinking(self, data: dict[str, object]) -> str:
        """Read the provider's separate `thinking` field off a single-shot response.
        `_content` reads `message.content` and the one-shot call drops `message.thinking`; this is
        the same read for the reasoning a thinking-capable model writes beside its content. Missing
        or odd-typed fields degrade to "", never raise."""
        message = data.get("message")
        text = message.get("thinking", "") if isinstance(message, dict) else ""
        return str(text)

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

    def _chat(
        self, prompt: str, system: str = "", images: tuple[str, ...] = ()
    ) -> dict[str, object]:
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

        headers, payload = self._request(prompt, system=system, images=images)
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
        self,
        prompt: str,
        tools: list[dict[str, object]] | None = None,
        system: str = "",
        images: tuple[str, ...] = (),
    ) -> dict[str, object]:
        """Async sibling of `_chat`. Same simple geometric retry (2026-08-09 halt-on-error
        rewrite): `max_retries` attempts, 1s/2s/4s backoff, then raise. Rate-limit halting is the
        honest response. Same response-body capture as `_chat` (see its docstring)."""
        import asyncio as _asyncio

        import httpx

        headers, payload = self._request(prompt, tools, system, images=images)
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

    async def astream_chat(
        self,
        prompt: str,
        tools: list[dict[str, object]] | None = None,
        system: str = "",
        images: tuple[str, ...] = (),
    ) -> AsyncIterator[dict[str, object]]:
        """One POST to /api/chat with `stream: true`, yielding each NDJSON chunk as a parsed dict
        . The final line carries `done: true`; `streamed_reply` assembles the reply
         from the accumulated `content` and that line.

         Same simple geometric retry as `_achat`: `max_retries` attempts, 1s/2s/4s backoff, then the
         same RuntimeError. A stream is different in one way — once a line has been yielded a retry
         would replay the caller's reasoning, so an error after the first yield re-raises at once.
         Blank lines are skipped; every other line is `json.loads`-ed."""
        import asyncio as _asyncio

        import httpx

        headers, payload = self._request(prompt, tools, system, images=images)
        payload["stream"] = True
        last_exc: Exception | None = None
        last_body: str = ""
        for attempt in range(self._max_retries):
            yielded = False
            try:
                async with httpx.AsyncClient(
                    timeout=httpx.Timeout(self._timeout, connect=10.0)
                ) as client:
                    async with client.stream(
                        "POST", self._endpoint, headers=headers, json=payload
                    ) as resp:
                        if resp.status_code >= 400:
                            last_body = (await resp.aread()).decode("utf-8", "replace")[:400]
                        resp.raise_for_status()
                        async for line in resp.aiter_lines():
                            if not line.strip():
                                continue
                            chunk = json.loads(line)
                            data: dict[str, object] = chunk if isinstance(chunk, dict) else {}
                            yielded = True
                            yield data
                return
            except httpx.HTTPError as exc:
                if yielded:
                    # A retry here would duplicate output the caller already read.
                    raise
                last_exc = exc
                if attempt < self._max_retries - 1:
                    await _asyncio.sleep(1.0 * (2**attempt))
        body_note = f" body={last_body!r}" if last_body else ""
        raise RuntimeError(
            f"OllamaResponder({self._model}) failed after {self._max_retries} attempts: "
            f"{last_exc!r}{body_note}"
        )

    def streamed_reply(self, content: str, final: dict[str, object]) -> ModelResponse:
        """Assemble a `ModelResponse` from a streamed reply's accumulated `content` and its final
        NDJSON line (the one with `done: true`). The final line's own `message.content` is empty —
        the text arrives chunk by chunk — so it is replaced with `content`; everything else on the
        line (done_reason, token counts, durations) is kept. `_content` and `_usage` do the reading,
        so a `done_reason == "length"` reply raises the same RuntimeError a single-shot call does
        and the token and latency fields are the provider's own."""
        message = final.get("message")
        base = message if isinstance(message, dict) else {}
        merged: dict[str, object] = {**final, "message": {**base, "content": content}}
        return ModelResponse(text=self._content(merged), usage=self._usage(merged, self._model))

    async def astream_tools(
        self,
        prompt: str,
        tools: list[dict[str, object]],
        *,
        system: str = "",
        images: tuple[str, ...] = (),
    ) -> AsyncIterator[ToolStreamEvent]:
        content = ""
        thinking = ""
        tool_calls: list[object] = []
        final: dict[str, object] = {}
        async for chunk in self.astream_chat(prompt, tools, system, images):
            message = chunk.get("message")
            if isinstance(message, dict):
                delta = message.get("thinking")
                if isinstance(delta, str) and delta:
                    thinking += delta
                    yield ToolStreamEvent(kind="thinking", text=delta)
                delta = message.get("content")
                if isinstance(delta, str) and delta:
                    content += delta
                    yield ToolStreamEvent(kind="content", text=delta)
                calls = message.get("tool_calls")
                if isinstance(calls, list):
                    tool_calls.extend(calls)
            if chunk.get("done"):
                final = chunk
        checked = self._content({**final, "message": {"content": content}})
        yield ToolStreamEvent(
            kind="done",
            message={"content": checked, "thinking": thinking, "tool_calls": tool_calls},
            usage=self._usage(final, self._model),
        )

    async def arespond(self, prompt: str, *, system: str = "") -> str:
        """Async, cancellable call (see `_achat`) — a private helper kept for callers that want the
        reply text without its usage; the merged `respond` computes the usage inline from the same
        `/api/chat` response."""
        return self._content(await self._achat(prompt, system=system))

    async def respond(self, request: ModelRequest) -> ModelResponse:
        """The one model-call seam (stage 6, the merge). This responder has a system channel, so the
        system text rides in `request.system` natively (no `joined_prompt` fold). One cancellable
        `/api/chat` call yields both the reply text and the provider's REAL `ModelUsage` — the token
        and latency accounting `_content` alone would throw away — wrapped as a `ModelResponse`."""
        data = await self._achat(request.prompt, system=request.system, images=request.images)
        return ModelResponse(
            text=self._content(data),
            usage=self._usage(data, self._model),
            thinking=self._thinking(data),
        )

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

    def vision_capable(self) -> bool:
        """Return whether the driver can read base64 image payloads (vision-tools).

        Reads `POST <base>/api/show` with the responder's own model tag, then reads the
        `capabilities` list. Returns True when the list contains the string `"vision"`, False
        when it is present without `"vision"`, and raises `ContextTokensUnknown` when the
        response carries no `capabilities` field. Same posture as `context_tokens`: probe each
        call, cache nothing.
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
                f"OllamaResponder.vision_capable: /api/show failed for {self._model!r}: {exc}"
            ) from exc
        except ValueError as exc:
            raise DriverIntrospectionUnavailable(
                f"OllamaResponder.vision_capable: /api/show returned unparseable body: {exc}"
            ) from exc
        capabilities = data.get("capabilities") if isinstance(data, dict) else None
        if capabilities is None:
            raise ContextTokensUnknown(
                f"OllamaResponder.vision_capable: {self._model!r} response has no capabilities field"
            )
        return "vision" in capabilities


class CliResponder:
    """A Responder backed by ANY command-line model or agent — Claude Code (`claude -p`), Gemini
    (`gemini -p`), or any CLI that takes a prompt and prints a reply. `respond(request)` runs the
    command over an async subprocess (the prompt on stdin, K348), captures stdout as the reply, and
    fails LOUD on a non-zero exit or empty output — never a silent stub. It has no native
    tool-calling, so Substrate's tool loop drives the tools via the text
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
        # The directory the CLI runs in: a session's workspace (). A CLI agent reads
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
        (a delegated child runs in its own workspace)."""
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
        """`argv`, once its program and working folder are known to exist. A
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

    async def astream(self, prompt: str, *, system: str = "") -> AsyncIterator[Any]:
        """One call of a streaming CLI, item by item: each tool call and result as the harness
        reports it, its token counts, and last its reply (`harness_streams.StreamReply`).
        Cancellable like `arespond`: a cancel kills the CLI's process group."""
        import asyncio as _asyncio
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
                    os.killpg(proc.pid, _signal.SIGKILL)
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
        """Async, cancellable call over an asyncio subprocess (the path `respond` uses).
        A streaming CLI's reply is the stream's final text."""
        import asyncio as _asyncio

        if self._stream_format is not None:
            from .harness_streams import StreamReply

            async for item in self.astream(prompt, system=system):
                if isinstance(item, StreamReply):
                    return item.text
            raise RuntimeError(f"CliResponder({self.name}) produced no reply in its stream")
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
                os.killpg(proc.pid, _signal.SIGKILL)
            except (ProcessLookupError, PermissionError):
                pass
            # reap the child. Unwaited, it stayed a zombie and its pipe transports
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
            # the user's interrupt cancels this call. Before, only a timeout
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

    async def respond(self, request: ModelRequest) -> ModelResponse:
        """The one model-call seam (stage 6, the merge). `CliResponder` has no provider accounting, so
        this inlines the cancellable CLI call and derives a word-count `ModelUsage`. The text routes
        through `arespond`: with a system channel the system text rides its own flag
        (`arespond(prompt, system=system)`), without one it folds into the prompt via `joined_prompt`.
        The stand-in usage counts the same strings regardless of which branch served the text —
        prompt_tokens = `len(joined_prompt(request.system, request.prompt).split())`,
        completion_tokens = `len(text.split())`, `wall_ms=0`, `estimated=True`."""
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


def joined_prompt(system: str, prompt: str) -> str:
    """The one string a responder with no system channel receives: the system text, a blank line,
    then the prompt (§ P.3). No system text leaves the prompt unchanged."""
    return f"{system}\n\n{prompt}" if system else prompt
