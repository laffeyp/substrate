# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that the Game of Life is a Topology with world and cell Producers."""

from __future__ import annotations


def test_game_of_life_topology_is_a_declaration() -> None:
    from substrate.topology.definition import Topology
    from substrate.examples.game_of_life import game_of_life_topology

    topo = game_of_life_topology()
    assert isinstance(topo, Topology)
    assert {p.kind for p in topo.producers} == {"world", "cell"}
    assert {t.id for t in topo.triggers} == {"cell-on-cell-tick", "world-on-cell-next"}
