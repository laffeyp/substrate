# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Sprint 377 — the Game of Life engine is a frozen ``Topology`` declaration.

The record-level guard for `game_of_life` and `game_of_life_glider` is the golden master
(`test_golden_master_18_360`).
"""

from __future__ import annotations


def test_game_of_life_topology_is_a_declaration() -> None:
    """The converted engine returns a frozen `Topology` whose Producer kinds derive from the body
    functions and whose Trigger ids fall out of the code — no builder-function form remains."""
    from substrate.kernel.topology import Topology
    from substrate.topologies.game_of_life import game_of_life_topology

    topo = game_of_life_topology()
    assert isinstance(topo, Topology)
    assert {p.kind for p in topo.producers} == {"world", "cell"}
    assert {t.id for t in topo.triggers} == {"cell-on-cell-tick", "world-on-cell-next"}
