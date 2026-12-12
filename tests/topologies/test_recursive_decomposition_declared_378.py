# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Sprint 378 — recursive_decomposition is a frozen ``Topology`` declaration with pinned names.

Producer kinds and Trigger ids are pinned to a closed `_Vocab` enum because the committed record and
`test_recursive_decomposition_topology` read them as a contract. The record-level guard (recursive
spawns included) is the golden master (`test_golden_master_18_360`).
"""

from __future__ import annotations

from substrate.agents.deterministic_responder import DeterministicResponder
from substrate.topologies.recursive_decomposition import recursive_decomposition_topology


def _ci_topology() -> object:
    # the CI-mode config bundled.py records under recursive_decomposition/records/ci_mode.record:
    # max_depth=2, fanout=2, DeterministicResponder(seed=3).
    return recursive_decomposition_topology(
        "build a feature", solver_model=DeterministicResponder(seed=3), max_depth=2, fanout=2
    )


def test_names_pinned_and_declaration_form() -> None:
    """The producer kinds and Trigger ids the record and the structural tests read are pinned (a
    contract on the record), and the topology is a frozen declaration, not a builder callback."""
    from substrate.kernel.topology import Topology

    topo = _ci_topology()
    assert isinstance(topo, Topology)
    assert {p.kind for p in topo.producers} == {"planner", "solver", "budget_guard"}
    assert {t.id for t in topo.triggers} == {"spawn-solver", "depth-budget"}
