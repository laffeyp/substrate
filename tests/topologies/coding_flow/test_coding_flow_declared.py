# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that coding_flow is a Topology of four producer kinds, three triggers and one view."""

from __future__ import annotations

from substrate.topology.definition import Topology
from substrate.topologies.coding_flow import coding_flow_topology
from substrate.topologies.coding_flow.topology import ci_responders
from substrate.topologies.coding_flow.task import kvstore_task


def test_coding_flow_is_a_topology_composing_the_fragment() -> None:
    topo = coding_flow_topology(kvstore_task(), responders=ci_responders(kvstore_task(), 1), n=1)
    assert isinstance(topo, Topology)
    assert [p.kind for p in topo.producers] == ["seeder", "drafter", "validator", "judge"]
    assert [t.id for t in topo.triggers] == ["draft", "validate", "judge"]
    assert [v.wire_name for v in topo.views] == ["verdicts"]
    assert len(topo.initial) == 1 and topo.initial[0].producer.kind == "seeder"
