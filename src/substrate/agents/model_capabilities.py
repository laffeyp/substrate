# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey

from __future__ import annotations

from collections.abc import AsyncIterator
from typing import Any, Protocol, runtime_checkable

from .model_call import ModelUsage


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
