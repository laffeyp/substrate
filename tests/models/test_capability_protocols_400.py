# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Sprint 400 — the three narrow capability Protocols the session and tool_loop probe for.

Card 400 adds `ToolCallingResponder`, `StreamingResponder`, and `DriverMetadata` to
`substrate.models` (homed in `adapters/models.py` beside `ModelUsage`, not `protocols.py`, which
sits below `adapters` in the import layering). The Protocols name exactly the surface the probes read
so a later card replaces `getattr(driver, "achat_tools")` / `getattr(driver, "astream")` /
`getattr(driver, "command")` with `isinstance` narrowing. This card changes no probe, no call site,
and no behaviour — the concrete drivers already carry the methods and attributes.

Each assertion below mirrors one probe:

  - `ToolCallingResponder` ← `callable(getattr(driver, "achat_tools", None))` and
    `achat_tools_metered` (session `__init__.py:550,746`, `tool_loop/__init__.py:229`).
    `OllamaResponder` carries both; `DeterministicResponder` carries neither.
  - `StreamingResponder` ← `callable(getattr(driver, "astream", None)) and
    bool(getattr(driver, "stream_format", None))` (session `__init__.py:855`). `CliResponder`
    carries both; `OllamaResponder` carries neither.
  - `DriverMetadata` ← `getattr(driver, "name", ...)` + `getattr(driver, "command", ())`
    (session `:757,974,1431`, `transcript.py:147`). `CliResponder` carries both; `OllamaResponder`
    carries neither.

Constructing each driver touches no network: `OllamaResponder.__init__` only sets fields, and
`CliResponder.__init__` only validates a non-empty command.
"""

from __future__ import annotations

from typing import get_type_hints, runtime_checkable

from substrate.agents.command_line.responder import CliResponder
from substrate.agents.deterministic_responder import DeterministicResponder
from substrate.agents.model_capabilities import (
    DriverMetadata,
    StreamingResponder,
    ToolCallingResponder,
)
from substrate.agents.ollama.responder import OllamaResponder


def _ollama() -> OllamaResponder:
    return OllamaResponder("llama3.2:1b")


def _cli() -> CliResponder:
    return CliResponder(["claude", "-p"])


def test_protocols_are_runtime_checkable() -> None:
    # The @runtime_checkable mark is what makes the isinstance probes below legal.
    for proto in (ToolCallingResponder, StreamingResponder, DriverMetadata):
        assert getattr(proto, "_is_runtime_protocol", False) is True
    # Re-applying runtime_checkable is a no-op; a plain call proves the mark holds.
    assert runtime_checkable(ToolCallingResponder) is ToolCallingResponder


def test_tool_calling_responder_capability() -> None:
    # OllamaResponder declares achat_tools + achat_tools_metered; the deterministic stand-in does not.
    assert isinstance(_ollama(), ToolCallingResponder) is True
    assert isinstance(DeterministicResponder(), ToolCallingResponder) is False
    # CliResponder drives tools through the text convention, not native achat_tools.
    assert isinstance(_cli(), ToolCallingResponder) is False


def test_streaming_responder_capability() -> None:
    # CliResponder carries astream + the stream_format property; the single-shot Ollama path does not.
    assert isinstance(_cli(), StreamingResponder) is True
    assert isinstance(_ollama(), StreamingResponder) is False
    assert isinstance(DeterministicResponder(), StreamingResponder) is False


def test_driver_metadata_capability() -> None:
    # CliResponder tags the record with name + command; OllamaResponder exposes neither.
    assert isinstance(_cli(), DriverMetadata) is True
    assert isinstance(_ollama(), DriverMetadata) is False
    assert isinstance(DeterministicResponder(), DriverMetadata) is False


def test_driver_metadata_reads_match_the_probes() -> None:
    # The typed reads a later card performs after isinstance narrowing return the probed values.
    cli = _cli()
    assert isinstance(cli, DriverMetadata)
    assert cli.name == "claude"
    assert cli.command == ("claude", "-p")


def test_driver_metadata_surface_is_name_and_command() -> None:
    # Faithfulness guard: DriverMetadata names exactly name + command (the surface any one concrete
    # driver actually carries). context_tokens / _model live on a different driver and are a separate
    # probe; bundling them here would leave DriverMetadata satisfied by no driver.
    hints = get_type_hints(DriverMetadata)
    assert set(hints) == {"name"}  # command is a property, not an annotated data member
    assert hints["name"] is str
    assert isinstance(getattr(DriverMetadata, "command"), property)
