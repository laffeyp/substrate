# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Back-compat re-exports — the model-adapter seam moved to `substrate.models` (a peer of `api`).

The concrete Responders (`DeterministicResponder` / `OllamaResponder`) and the `ModelUsage` event
now live in `substrate.models` (see its docstring for why the seam was a mis-file under the
acceptance-test `reference` package). This module re-exports them so every
existing import keeps working unchanged: the public `from substrate.reference import ...` surface
(consumed by substrate-ui) and the topologies'/assay's `from ...reference._models import ...`.

New code should import from `substrate.models`.
"""

from __future__ import annotations

from ..models.models import (
    CliResponder,
    DeterministicResponder,
    ModelUsage,
    OllamaResponder,
    Responder,
)

__all__ = [
    "Responder",
    "DeterministicResponder",
    "OllamaResponder",
    "CliResponder",
    "ModelUsage",
]
