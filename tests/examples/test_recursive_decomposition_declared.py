# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Sprint 378 — recursive_decomposition is a frozen ``Topology`` declaration with pinned names.

Producer kinds and Trigger ids are pinned to a closed `_Vocab` enum because the committed record and
`test_recursive_decomposition_topology` read them as a contract. The record-level guard (recursive
spawns included) is the golden master (`test_golden_master_18_360`).
"""

from __future__ import annotations

from substrate.models.deterministic_responder import DeterministicResponder
from substrate.examples.recursive_decomposition import recursive_decomposition_topology


def _ci_topology() -> object:
    return recursive_decomposition_topology(
        "build a feature", solver_model=DeterministicResponder(seed=3), max_depth=2, fanout=2
    )


def test_names_pinned_and_declaration_form() -> None:
    from substrate.topology.definition import Topology

    topo = _ci_topology()
    assert isinstance(topo, Topology)
    assert {p.kind for p in topo.producers} == {"planner", "solver", "budget_guard"}
    assert {t.id for t in topo.triggers} == {"spawn-solver", "depth-budget"}
