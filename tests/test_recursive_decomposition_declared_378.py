# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Sprint 378 — recursive_decomposition converted to a frozen ``Topology`` declaration.

Stage 5, group 3 of the substrate refactor. ``recursive_decomposition_topology`` now returns a
frozen ``Topology`` (was a ``Callable[[TopologyBuilder], None]``) built from typed parts, with the
producer kinds and Trigger ids pinned to a closed ``_Vocab`` enum because the committed record and
``test_recursive_decomposition_topology`` read them as a contract.

The guard here is card 374's: the pre-conversion committed ``ci_mode`` record — frozen verbatim
under ``tests/support/pre378_records/recursive_decomposition`` before the regeneration — and the
shipped declaration run on the real ``Runtime`` are compared with card 359's ``all_divergences``
under a committed old->new derived-name map, and the result is ``[]``. The recursion is exercised:
the CI config (``max_depth=2``, ``fanout=2``) spawns the full solver tree (one ``spawn-solver``
Trigger firing at depth 1 and depth 2), and the frozen record carries those recursive spawns, so a
``[]`` verdict proves the parent->child spawning is byte-identical. The only difference the
conversion introduces is ``fingerprint.qualname`` (the bodies moved off a factory lambda onto the
named ``plan`` / ``solve`` / ``guard`` functions), carried by the map; every producer kind and
Trigger id is pinned and so unchanged.

The map is committed under ``tests/golden/name_map_recursive_decomposition_378.json``. The golden
master (``test_golden_master_18_360``) separately proves a fresh run equals the regenerated
committed record under an empty map.
"""

from __future__ import annotations

import json
from pathlib import Path

from substrate.api import Runtime, all_divergences, read_record
from substrate.reference._models import DeterministicResponder
from substrate.topologies.recursive_decomposition import recursive_decomposition_topology
from tests.support.manifest_field import without_initial_producers

# the pre-conversion committed record, frozen verbatim as the "old" side of the equivalence.
_OLD = Path(__file__).parent / "support" / "pre378_records" / "recursive_decomposition"
_GOLDEN = Path(__file__).parent / "golden"


def _name_map() -> dict[str, str]:
    return json.loads((_GOLDEN / "name_map_recursive_decomposition_378.json").read_text())


def _ci_topology() -> object:
    # the CI-mode config bundled.py records under recursive_decomposition/records/ci_mode.record:
    # max_depth=2, fanout=2, DeterministicResponder(seed=3). The spawn tree is planner -> 2 subtasks
    # @1 -> 2 solvers @1 -> 4 subtasks @2 -> 4 solvers @2, so the recursive spawns are on the record.
    return recursive_decomposition_topology(
        "build a feature", solver_model=DeterministicResponder(seed=3), max_depth=2, fanout=2
    )


async def test_declaration_equals_pre_conversion_record(tmp_path: Path) -> None:
    """The shipped `Topology` declaration's events equal the pre-conversion builder's committed
    record under the committed old->new derived-name map — the recursive child spawns included (only
    `fingerprint.qualname` differs)."""
    assert _OLD.exists(), f"frozen pre-conversion record missing at {_OLD}"
    new = tmp_path / "recursive_decomposition"
    await Runtime(new).run(_ci_topology())  # type: ignore[arg-type]
    # same number of frames on both sides (a pure rename never adds or drops a frame).
    assert len(list(read_record(str(_OLD)))) == len(list(read_record(str(new))))
    diffs = without_initial_producers(all_divergences(str(_OLD), str(new), _name_map()))
    assert diffs == [], f"{[(d.seq, d.field, d.value_a, d.value_b) for d in diffs]}"


def test_names_pinned_and_declaration_form() -> None:
    """The producer kinds and Trigger ids the record and the structural tests read are pinned (a
    contract on the record), and the topology is a frozen declaration, not a builder callback."""
    from substrate.declaration import Topology

    topo = _ci_topology()
    assert isinstance(topo, Topology)
    assert {p.kind for p in topo.producers} == {"planner", "solver", "budget_guard"}
    assert {t.id for t in topo.triggers} == {"spawn-solver", "depth-budget"}
