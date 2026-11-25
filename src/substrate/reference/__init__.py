# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Reference topologies R-1/R-2/R-3 (product §8) — acceptance tests, not product features.

Dual-mode: CI mode (deterministic stand-in Producers, gated every commit) proves the wiring;
walkthrough mode (real local LLMs via the openai-compat adapter) proves the claim each
topology exists to demonstrate. These are topology-layer code — they import only
`substrate.api` (like the CLI), never kernel internals.

The model-adapter seam is re-exported here (review #23): a topology that wants a custom LLM
backend implements `Responder` (`respond(prompt: str) -> str`) and hands it to the topology —
import it from `substrate.reference`, not the underscore `_models` module.
"""

from ._models import (
    CliResponder,
    DeterministicResponder,
    ModelUsage,
    OllamaResponder,
    Responder,
    call_responder,
    call_responder_metered,
)

# The reference topologies, each a frozen ``Topology`` declaration (refactor stage 5). The exports
# point at the shipped declaration forms; the builder-function forms are gone.
from .r1_ensemble import ensemble_topology
from .r2_pipeline import operator_override, pipeline_topology
from .r3_codesynth import codesynth_composed_topology, codesynth_inner_topology

__all__ = [
    "Responder",
    "DeterministicResponder",
    "OllamaResponder",
    "CliResponder",
    "call_responder",
    "ModelUsage",
    "call_responder_metered",
    "ensemble_topology",
    "pipeline_topology",
    "operator_override",
    "codesynth_composed_topology",
    "codesynth_inner_topology",
]
