# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey

from __future__ import annotations

from collections.abc import AsyncIterator
from typing import Any, Protocol, runtime_checkable

from .model_call import ModelUsage


class DriverIntrospectionUnavailable(Exception):
    """The model server's introspection endpoint could not be read: the connection was refused,
    the request timed out, or the body was malformed."""


class ContextTokensUnknown(Exception):
    """The model server answered but declared nothing the caller asked for: no context length,
    or no capability list."""


@runtime_checkable
class ToolCallingResponder(Protocol):
    """A responder that calls native function tools. `achat_tools` returns the reply message;
    `achat_tools_metered` returns it with its `ModelUsage`. Both are async, so presence is the
    whole test for `isinstance`."""

    async def achat_tools(
        self, prompt: str, tools: list[dict[str, object]], *, system: str = ""
    ) -> dict[str, object]: ...

    async def achat_tools_metered(
        self, prompt: str, tools: list[dict[str, object]], *, system: str = ""
    ) -> tuple[dict[str, object], ModelUsage]: ...


@runtime_checkable
class StreamingResponder(Protocol):
    """A command-line harness that prints its own event stream. `stream_format` names the format
    `parser_for` keys on; `system_channel` says whether `astream` takes system text natively;
    `astream` yields the stream's items. `astream` is declared a plain method returning
    `AsyncIterator` because the adapter implements it as an async generator."""

    @property
    def stream_format(self) -> str | None: ...

    @property
    def system_channel(self) -> bool: ...

    def astream(self, prompt: str, *, system: str = "") -> AsyncIterator[Any]: ...


@runtime_checkable
class CommandMetadata(Protocol):
    """What a command-line adapter tags a record with: `name`, the model id a usage event
    carries, and `command`, the argv a turn record carries."""

    name: str

    @property
    def command(self) -> tuple[str, ...]: ...


@runtime_checkable
class ModelIntrospection(Protocol):
    """What a responder exposes for context sizing: `model`, the model id a turn record tags, and
    `context_tokens()`, the advertised context window in tokens. `context_tokens` raises
    `DriverIntrospectionUnavailable` when the endpoint cannot be read and `ContextTokensUnknown`
    when the model advertises no length."""

    @property
    def model(self) -> str: ...

    def context_tokens(self) -> int: ...


@runtime_checkable
class VisionCapable(Protocol):
    """`vision_capable()` is True when the responder reads base64 image payloads and False when
    it does not; it raises `ContextTokensUnknown` when the endpoint lists no capabilities."""

    def vision_capable(self) -> bool: ...
