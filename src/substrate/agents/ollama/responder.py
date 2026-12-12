# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey

from __future__ import annotations

from collections.abc import AsyncIterator
from dataclasses import dataclass

from ..model_call import ModelRequest, ModelResponse, ModelUsage
from . import introspection
from .connection import (
    is_ollama_cloud_model,
    ollama_base_url,
    post_chat,
    post_chat_async,
    stream_chat,
)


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
        headers, payload = self._request(prompt, system=system, images=images)
        return post_chat(
            self._endpoint,
            headers,
            payload,
            model=self._model,
            max_retries=self._max_retries,
            timeout=self._timeout,
        )

    async def _achat(
        self,
        prompt: str,
        tools: list[dict[str, object]] | None = None,
        system: str = "",
        images: tuple[str, ...] = (),
    ) -> dict[str, object]:
        headers, payload = self._request(prompt, tools, system, images=images)
        return await post_chat_async(
            self._endpoint,
            headers,
            payload,
            model=self._model,
            max_retries=self._max_retries,
            timeout=self._timeout,
        )

    def astream_chat(
        self,
        prompt: str,
        tools: list[dict[str, object]] | None = None,
        system: str = "",
        images: tuple[str, ...] = (),
    ) -> AsyncIterator[dict[str, object]]:
        headers, payload = self._request(prompt, tools, system, images=images)
        return stream_chat(
            self._endpoint,
            headers,
            payload,
            model=self._model,
            max_retries=self._max_retries,
            timeout=self._timeout,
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
        return introspection.context_tokens(self._endpoint, self._model)

    def vision_capable(self) -> bool:
        return introspection.vision_capable(self._endpoint, self._model)
