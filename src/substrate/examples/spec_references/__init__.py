# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Exports the three reference topologies: ensemble, pipeline and code synthesis."""

from substrate.examples.spec_references.codesynth import codesynth_composed_topology
from substrate.examples.spec_references.ensemble import ensemble_topology
from substrate.examples.spec_references.pipeline import (
    OperatorOverride,
    operator_override,
    pipeline_topology,
)

__all__ = [
    "OperatorOverride",
    "codesynth_composed_topology",
    "ensemble_topology",
    "operator_override",
    "pipeline_topology",
]
