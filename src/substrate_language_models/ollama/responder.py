# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The Responder for a model served by Ollama, with tool calls, streaming and thinking."""

from __future__ import annotations

import asyncio
import contextlib
import functools
from collections.abc import AsyncIterator
from dataclasses import dataclass

from ..model_call import ModelRequest, ModelResponse, ModelUsage
from . import introspection
from .connection import is_ollama_cloud_model, ollama_base_url, post_chat, stream_chat


@dataclass(frozen=True)
class ToolStreamEvent:
    kind: str
    text: str = ""
    message: dict[str, object] | None = None
    usage: ModelUsage | None = None


def ollama_think_field(reasoning_effort: str | None, *, think: bool) -> bool | str:
    if reasoning_effort is None:
        return think
    if reasoning_effort == "off":
        return False
    return reasoning_effort


class OllamaResponder:
    def __init__(
        self,
        model: str,
        *,
        base_url: str | None = None,
        api_key: str | None = None,
        temperature: float = 0.0,
        max_tokens: int = 0,
        num_ctx: int | None = None,
        num_predict: int | None = None,
        think: bool = False,
        timeout: float | None = None,
        max_retries: int = 3,
        system: str | None = None,
        seed: int | None = None,
        reasoning_effort: str | None = None,
        wait_when_busy: bool = True,
    ) -> None:
        self._endpoint = f"{ollama_base_url(base_url)}/api/chat"
        self._model = model
        self._api_key = api_key
        self._temperature = temperature
        self._seed = seed
        self._max_tokens = num_predict
        if num_predict is None and max_tokens > 0:
            self._max_tokens = max_tokens
        self._num_ctx = num_ctx
        self._think = think
        self._reasoning_effort = reasoning_effort
        self._timeout = timeout
        self._max_retries = max_retries
        self._wait_when_busy = wait_when_busy
        self._system = system

    system_channel = True

    @property
    def model(self) -> str:
        return self._model

    @property
    def thinking(self) -> bool:
        if self._reasoning_effort is not None and self._reasoning_effort != "off":
            return True
        return self._think

    @functools.cached_property
    def _window_to_send(self) -> int | None:
        if self._num_ctx is not None or is_ollama_cloud_model(self._model):
            return self._num_ctx
        return self.context_tokens()

    def chat_request(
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
        options: dict[str, object] = {"temperature": self._temperature}
        if self._window_to_send is not None:
            options["num_ctx"] = self._window_to_send
        if self._max_tokens is not None:
            options["num_predict"] = self._max_tokens
        if self._seed is not None:
            options["seed"] = self._seed
        think = ollama_think_field(self._reasoning_effort, think=self._think)
        payload: dict[str, object] = {
            "model": self._model,
            "messages": messages,
            "stream": False,
            "think": think,
            "options": options,
        }
        if tools:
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
        message = data.get("message")
        text = message.get("thinking", "") if isinstance(message, dict) else ""
        return str(text)

    @staticmethod
    def _usage(data: dict[str, object], model: str) -> ModelUsage:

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
            estimated=False,
        )

    async def _async_chat(
        self,
        prompt: str,
        tools: list[dict[str, object]] | None = None,
        system: str = "",
        images: tuple[str, ...] = (),
    ) -> dict[str, object]:
        headers, payload = await asyncio.to_thread(self.chat_request, prompt, tools, system, images)
        return await post_chat(
            self._endpoint,
            headers,
            payload,
            model=self._model,
            max_retries=self._max_retries,
            timeout=self._timeout,
            wait_when_busy=self._wait_when_busy,
        )

    async def astream_chat(
        self,
        prompt: str,
        tools: list[dict[str, object]] | None = None,
        system: str = "",
        images: tuple[str, ...] = (),
    ) -> AsyncIterator[dict[str, object]]:
        headers, payload = await asyncio.to_thread(self.chat_request, prompt, tools, system, images)
        chunks = stream_chat(
            self._endpoint,
            headers,
            payload,
            model=self._model,
            max_retries=self._max_retries,
            timeout=self._timeout,
            wait_when_busy=self._wait_when_busy,
        )
        async with contextlib.aclosing(chunks) as stream:
            async for chunk in stream:
                yield chunk

    def streamed_reply(self, content: str, final: dict[str, object]) -> ModelResponse:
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
        return self._content(await self._async_chat(prompt, system=system))

    async def respond(self, request: ModelRequest) -> ModelResponse:
        data = await self._async_chat(request.prompt, system=request.system, images=request.images)
        return ModelResponse(
            text=self._content(data),
            usage=self._usage(data, self._model),
            thinking=self._thinking(data),
        )

    async def achat_tools(
        self, prompt: str, tools: list[dict[str, object]], *, system: str = ""
    ) -> dict[str, object]:
        data = await self._async_chat(prompt, tools, system)
        message = data.get("message")
        return message if isinstance(message, dict) else {"content": "", "tool_calls": []}

    async def achat_tools_metered(
        self, prompt: str, tools: list[dict[str, object]], *, system: str = ""
    ) -> tuple[dict[str, object], ModelUsage]:
        data = await self._async_chat(prompt, tools, system)
        msg = data.get("message")
        message = msg if isinstance(msg, dict) else {"content": "", "tool_calls": []}
        return message, self._usage(data, self._model)

    def context_tokens(self) -> int:
        return introspection.context_tokens(self._endpoint, self._model)

    def vision_capable(self) -> bool:
        return introspection.vision_capable(self._endpoint, self._model)
