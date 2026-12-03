# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Sprint 377 — the Game of Life engine converted to a frozen ``Topology`` declaration.

Stage 5, group 3 of the substrate refactor. ``game_of_life_topology`` now returns a frozen
``Topology`` (was a ``Callable[[TopologyBuilder], None]``).

The engine is shared, so TWO committed ``ci_mode`` records are regenerated, not one: the
``game_of_life_glider`` arm (``bundled.py``: ``game_of_life_topology(initial=glider(),
generations=4)``) runs the same engine. For each, the pre-conversion committed record — frozen
verbatim under ``tests/support/pre377_records/<name>`` before the regeneration — and the shipped
declaration run on the real ``Runtime`` are compared with card 359's ``all_divergences`` under a
committed old->new derived-name map, and the result is ``[]``: the only differences the conversion
introduces are the derived names (Trigger ids ``compute-cell`` -> ``cell-on-cell-tick`` and ``step``
-> ``world-on-cell-next``) and ``fingerprint.qualname`` (``_world_factory.<locals>.<lambda>`` ->
``_world_factory.<locals>.world`` and the ``cell`` sibling), all carried by the map.

The two maps are committed under ``tests/golden/name_map_game_of_life*_377.json``. The golden master
(``test_golden_master_18_360``) separately proves a fresh run equals the regenerated committed
record under an empty map.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from substrate.api import Runtime, all_divergences, read_record
from substrate.topologies import bundled
from tests.support.manifest_field import without_initial_producers

# the pre-conversion committed records, frozen verbatim as the "old" side of the equivalence.
_OLD = Path(__file__).parent / "support" / "pre377_records"
_GOLDEN = Path(__file__).parent / "golden"

# every bundled topology that runs the Game of Life engine (hence whose record the conversion
# touches). `game_of_life_glider` is the second: same engine, a 7x7 glider for four generations.
_GAME_OF_LIFE_TOPOLOGIES = ["game_of_life", "game_of_life_glider"]


def _name_map(name: str) -> dict[str, str]:
    return json.loads((_GOLDEN / f"name_map_{name}_377.json").read_text())


@pytest.mark.parametrize("name", _GAME_OF_LIFE_TOPOLOGIES)
async def test_declaration_equals_pre_conversion_record(name: str, tmp_path: Path) -> None:
    """For each Game-of-Life-engine topology: the shipped `Topology` declaration's events equal the
    pre-conversion builder's committed record under the committed old->new derived-name map (only
    derived names and `fingerprint.qualname` differ)."""
    old = _OLD / name
    assert old.exists(), f"{name}: frozen pre-conversion record missing at {old}"
    new = tmp_path / name
    await Runtime(new).run(bundled.BUNDLED[name]())
    # same number of frames on both sides (a pure rename never adds or drops a frame).
    assert len(list(read_record(str(old)))) == len(list(read_record(str(new))))
    diffs = without_initial_producers(all_divergences(str(old), str(new), _name_map(name)))
    assert diffs == [], f"{name}: {[(d.seq, d.field, d.value_a, d.value_b) for d in diffs]}"


def test_game_of_life_topology_is_a_declaration() -> None:
    """The converted engine returns a frozen `Topology` whose Producer kinds derive from the body
    functions and whose Trigger ids fall out of the code — no builder-function form remains."""
    from substrate.declaration import Topology
    from substrate.topologies.game_of_life import game_of_life_topology

    topo = game_of_life_topology()
    assert isinstance(topo, Topology)
    assert {p.kind for p in topo.producers} == {"world", "cell"}
    assert {t.id for t in topo.triggers} == {"cell-on-cell-tick", "world-on-cell-next"}
