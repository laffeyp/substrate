# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey

from __future__ import annotations

from typing import Protocol, runtime_checkable

from msgspec import Struct


class ModelUsage(Struct, frozen=True):
    model: str
    prompt_tokens: int
    completion_tokens: int
    wall_ms: int
    estimated: bool = False

    def total_tokens(self) -> int:
        return self.prompt_tokens + self.completion_tokens


class ModelRequest(Struct, frozen=True):
    prompt: str
    system: str = ""
    images: tuple[str, ...] = ()


class ModelResponse(Struct, frozen=True):
    text: str
    usage: ModelUsage
    thinking: str = ""


@runtime_checkable
class Responder(Protocol):
    async def respond(self, request: ModelRequest) -> ModelResponse: ...


class ProviderStatusError(RuntimeError):
    def __init__(self, status: int, retry_after: float | None, body: str) -> None:
        super().__init__(f"provider returned HTTP {status}: body={body!r}")
        self.status = status
        self.retry_after = retry_after
        self.body = body


def parse_retry_after(header: str | None) -> float | None:
    if not header:
        return None
    try:
        return float(header)
    except (TypeError, ValueError):
        return None


def joined_prompt(system: str, prompt: str) -> str:
    return f"{system}\n\n{prompt}" if system else prompt
