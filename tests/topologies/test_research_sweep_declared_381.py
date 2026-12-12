# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Sprint 381 — research_sweep is a frozen ``Topology`` authored from the typed declaration
primitives.

The record-level guard for the committed `ci_mode` record is the golden master
(`test_golden_master_18_360`).
"""

from __future__ import annotations

from substrate.kernel.topology import Topology
from substrate.topologies.applications.research_sweep import research_sweep_topology
from substrate.topologies import _research_sweep_ci


def test_research_sweep_is_a_topology_built_from_primitives() -> None:
    """The converted application returns a frozen ``Topology`` (not a builder callback), with the
    seeder as its run-start Initial and the four bodies deriving the committed record's Producer
    kinds."""
    topo = _research_sweep_ci()
    assert isinstance(topo, Topology)
    assert len(topo.initial) == 1 and topo.initial[0].producer.kind == "seeder"
    assert [p.kind for p in topo.producers] == ["seeder", "reader", "critic", "synthesizer"]
    assert [t.id for t in topo.triggers] == ["read", "critique", "synthesize"]
    assert [v.wire_name for v in topo.views] == ["findings"]


def test_empty_document_set_still_refused_at_build() -> None:
    """The empty-corpus guard (F-4 class) survives the conversion: no documents is refused before
    any run, not finalised with no Synthesis."""
    import pytest

    from substrate.agents.deterministic_responder import DeterministicResponder

    with pytest.raises(ValueError, match="empty"):
        research_sweep_topology(
            "q",
            [],
            reader=DeterministicResponder(seed=0),
            critic=DeterministicResponder(seed=1),
            synthesizer=DeterministicResponder(seed=2),
        )
