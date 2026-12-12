# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Card 402 — the driver-metadata capability Protocols are faithful to the real adapters.

Card 402 replaced the `getattr(driver, "name"|"command"|"context_tokens"|"_model")` metadata
probes in `session/__init__.py` and `transcript.py` with `isinstance` narrowing on
`CommandMetadata` (name+command) and `ModelIntrospection` (context_tokens+model). The migration
is behavior-preserving only while `isinstance(driver, Protocol)` is True exactly when the old
per-attribute `getattr` found its attribute. The golden master exercises only the
`DeterministicResponder` else-branch (every narrow False, the defaults fire); this test pins the
True-branch — `OllamaResponder` is a `ModelIntrospection`, `CommandLineResponder` is a
`CommandMetadata` — and the disjointness that makes the two Protocols a faithful split (the
card-400 finding: no concrete driver carries both surfaces). Without this, the
`ModelIntrospection` path has no non-realmodel regression guard.
"""

from __future__ import annotations

from substrate.agents.command_line.responder import CommandLineResponder
from substrate.agents.deterministic_responder import DeterministicResponder
from substrate.agents.model_capabilities import CommandMetadata, ModelIntrospection
from substrate.agents.ollama.responder import OllamaResponder


def _ollama() -> OllamaResponder:
    return OllamaResponder("qwen2.5-coder:7b")


def _cli() -> CommandLineResponder:
    return CommandLineResponder(name="claude", command=["claude", "-p"])


def test_model_introspection_matches_ollama_only() -> None:
    # OllamaResponder is the sole context_tokens/model holder; the metadata probe for
    # context_tokens/_model narrows on ModelIntrospection and must hit exactly it.
    assert isinstance(_ollama(), ModelIntrospection)
    assert not isinstance(DeterministicResponder(seed=1), ModelIntrospection)
    assert not isinstance(_cli(), ModelIntrospection)


def test_command_metadata_matches_cli_only() -> None:
    # CommandLineResponder is the sole name+command holder; the name/command probes narrow on it.
    assert isinstance(_cli(), CommandMetadata)
    assert not isinstance(_ollama(), CommandMetadata)
    assert not isinstance(DeterministicResponder(seed=1), CommandMetadata)


def test_public_model_reads_the_private_id() -> None:
    # The probe reads the model id through the public `model` property (card 402), not a
    # getattr reach into `_model`; the property returns exactly what __init__ set.
    o = _ollama()
    assert o.model == "qwen2.5-coder:7b"


def test_the_two_metadata_surfaces_are_disjoint() -> None:
    # The split into two Protocols is faithful because no concrete driver carries both
    # surfaces (the card-400 finding a four-member Protocol would have broken).
    for driver in (_ollama(), _cli(), DeterministicResponder(seed=1)):
        assert not (isinstance(driver, CommandMetadata) and isinstance(driver, ModelIntrospection))
