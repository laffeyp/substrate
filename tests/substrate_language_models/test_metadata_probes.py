# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that the metadata protocols match the Ollama and command-line responders."""

from __future__ import annotations

from substrate_language_models.command_line.responder import CommandLineResponder
from substrate_language_models.deterministic_responder import DeterministicResponder
from substrate_language_models.model_capabilities import CommandMetadata, ModelIntrospection
from substrate_language_models.ollama.responder import OllamaResponder


def _ollama() -> OllamaResponder:
    return OllamaResponder("qwen2.5-coder:7b")


def _cli() -> CommandLineResponder:
    return CommandLineResponder(name="claude", command=["claude", "-p"])


def test_model_introspection_matches_ollama_only() -> None:
    assert isinstance(_ollama(), ModelIntrospection)
    assert not isinstance(DeterministicResponder(seed=1), ModelIntrospection)
    assert not isinstance(_cli(), ModelIntrospection)


def test_command_metadata_matches_cli_only() -> None:
    assert isinstance(_cli(), CommandMetadata)
    assert not isinstance(_ollama(), CommandMetadata)
    assert not isinstance(DeterministicResponder(seed=1), CommandMetadata)


def test_public_model_reads_the_private_id() -> None:
    o = _ollama()
    assert o.model == "qwen2.5-coder:7b"


def test_the_two_metadata_surfaces_are_disjoint() -> None:
    for driver in (_ollama(), _cli(), DeterministicResponder(seed=1)):
        assert not (isinstance(driver, CommandMetadata) and isinstance(driver, ModelIntrospection))
