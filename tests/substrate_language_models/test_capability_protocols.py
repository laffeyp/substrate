# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests which responders satisfy the tool-calling, streaming and command-metadata protocols."""

from __future__ import annotations

from typing import get_type_hints, runtime_checkable

from substrate_language_models.command_line.responder import CommandLineResponder
from substrate_language_models.deterministic_responder import DeterministicResponder
from substrate_language_models.model_capabilities import (
    CommandMetadata,
    StreamingResponder,
    ToolCallingResponder,
)
from substrate_language_models.ollama.responder import OllamaResponder


def _ollama() -> OllamaResponder:
    return OllamaResponder("llama3.2:1b")


def _cli() -> CommandLineResponder:
    return CommandLineResponder(["claude", "-p"])


def test_protocols_are_runtime_checkable() -> None:
    for proto in (ToolCallingResponder, StreamingResponder, CommandMetadata):
        assert getattr(proto, "_is_runtime_protocol", False) is True
    assert runtime_checkable(ToolCallingResponder) is ToolCallingResponder


def test_tool_calling_responder_capability() -> None:
    assert isinstance(_ollama(), ToolCallingResponder) is True
    assert isinstance(DeterministicResponder(), ToolCallingResponder) is False
    assert isinstance(_cli(), ToolCallingResponder) is False


def test_streaming_responder_capability() -> None:
    assert isinstance(_cli(), StreamingResponder) is True
    assert isinstance(_ollama(), StreamingResponder) is False
    assert isinstance(DeterministicResponder(), StreamingResponder) is False


def test_command_metadata_capability() -> None:
    assert isinstance(_cli(), CommandMetadata) is True
    assert isinstance(_ollama(), CommandMetadata) is False
    assert isinstance(DeterministicResponder(), CommandMetadata) is False


def test_command_metadata_reads_match_the_probes() -> None:
    cli = _cli()
    assert isinstance(cli, CommandMetadata)
    assert cli.name == "claude"
    assert cli.command == ("claude", "-p")


def test_command_metadata_surface_is_name_and_command() -> None:
    hints = get_type_hints(CommandMetadata)
    assert set(hints) == {"name"}
    assert hints["name"] is str
    assert isinstance(getattr(CommandMetadata, "command"), property)
