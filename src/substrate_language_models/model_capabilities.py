# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Protocols a Responder may also meet: tools, streaming, metadata, introspection and vision."""

from __future__ import annotations

from collections.abc import AsyncIterator
from typing import Protocol, runtime_checkable

from .command_line.stream_parsers import StreamItem
from .exceptions import ContextLengthUnknown as ContextLengthUnknown
from .exceptions import IntrospectionUnavailable as IntrospectionUnavailable
from .model_call import ModelUsage


@runtime_checkable
class ToolCallingResponder(Protocol):
    async def achat_tools(
        self, prompt: str, tools: list[dict[str, object]], *, system: str = ""
    ) -> dict[str, object]: ...

    async def achat_tools_metered(
        self, prompt: str, tools: list[dict[str, object]], *, system: str = ""
    ) -> tuple[dict[str, object], ModelUsage]: ...


@runtime_checkable
class StreamingResponder(Protocol):
    @property
    def stream_format(self) -> str | None: ...

    @property
    def system_channel(self) -> bool: ...

    def astream(self, prompt: str, *, system: str = "") -> AsyncIterator[StreamItem]: ...


@runtime_checkable
class CommandMetadata(Protocol):
    name: str

    @property
    def command(self) -> tuple[str, ...]: ...


@runtime_checkable
class ModelIntrospection(Protocol):
    @property
    def model(self) -> str: ...

    def context_tokens(self) -> int: ...


@runtime_checkable
class VisionCapable(Protocol):
    def vision_capable(self) -> bool: ...
