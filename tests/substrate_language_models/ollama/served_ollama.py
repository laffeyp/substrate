# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""A stand-in for an Ollama server: it answers each request and keeps it."""

from __future__ import annotations

from collections.abc import Callable

import httpx
import pytest


def serve(
    monkeypatch: pytest.MonkeyPatch, handler: Callable[[httpx.Request], httpx.Response]
) -> list[httpx.Request]:
    show(monkeypatch, 131_072)
    seen: list[httpx.Request] = []

    def respond(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        return handler(request)

    real = httpx.AsyncClient
    monkeypatch.setattr(
        httpx, "AsyncClient", lambda **kw: real(transport=httpx.MockTransport(respond), **kw)
    )
    return seen


def show(monkeypatch: pytest.MonkeyPatch, context_length: int) -> list[str]:
    asked: list[str] = []

    def post(url: str, json: dict[str, str], timeout: httpx.Timeout) -> httpx.Response:
        asked.append(json["name"])
        shown = {"model_info": {"llama.context_length": context_length}}
        return httpx.Response(200, json=shown, request=httpx.Request("POST", url))

    monkeypatch.setattr(httpx, "post", post)
    return asked
