# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Sprint 381 — research_sweep converted from the builder form to a frozen ``Topology``.

Stage 5, group 5 of the substrate refactor. ``research_sweep_topology`` authored from the typed
declaration primitives (``Producer`` / ``View`` / ``Trigger`` / ``Topology``) instead of the
``Callable[[TopologyBuilder], None]`` builder callback — the code_review pattern, since research_sweep
authors from primitives rather than composing another topology's fragment.

research_sweep has a committed ``ci_mode`` record, so the equivalence compares a fresh CI run of the
converted declaration against the committed record under a committed old->new name map (card 359's
``all_divergences``). The conversion moves only ``fingerprint.qualname`` — each producer body stops
being wrapped in a factory ``<lambda>`` and becomes the named body function the Producer declares — so
the map carries exactly those four qualname renames. The four Producer kinds (``seeder`` / ``reader`` /
``critic`` / ``synthesizer``) derive from the bodies and already equal the committed record's kinds; the
three Trigger ids (``read`` / ``critique`` / ``synthesize``) and the ``findings`` View pin to the
``_Vocab`` enum, so nothing else moves.

The map is committed under ``tests/golden/name_map_research_sweep_381.json``.
"""

from __future__ import annotations

import json
from pathlib import Path

from substrate.api import Runtime, all_divergences, read_record
from substrate.declaration import Topology
from substrate.topologies import bundled
from substrate.topologies.applications.research_sweep import research_sweep_topology
from substrate.topologies.bundled import _research_sweep_ci

_GOLDEN = Path(__file__).parent / "golden"


def _name_map() -> dict[str, str]:
    return json.loads((_GOLDEN / "name_map_research_sweep_381.json").read_text())


def test_research_sweep_is_a_topology_built_from_primitives() -> None:
    """The converted application returns a frozen ``Topology`` (not a builder callback), with the seeder
    as its run-start Initial and the four bodies deriving the committed record's Producer kinds."""
    topo = _research_sweep_ci()
    assert isinstance(topo, Topology)
    assert len(topo.initial) == 1 and topo.initial[0].producer.kind == "seeder"
    assert [p.kind for p in topo.producers] == ["seeder", "reader", "critic", "synthesizer"]
    assert [t.id for t in topo.triggers] == ["read", "critique", "synthesize"]
    assert [v.wire_name for v in topo.views] == ["findings"]


def test_empty_document_set_still_refused_at_build() -> None:
    """The empty-corpus guard (F-4 class) survives the conversion: no documents is refused before any
    run, not finalised with no Synthesis."""
    import pytest

    from substrate.adapters import DeterministicResponder

    with pytest.raises(ValueError, match="empty"):
        research_sweep_topology(
            "q",
            [],
            reader=DeterministicResponder(seed=0),
            critic=DeterministicResponder(seed=1),
            synthesizer=DeterministicResponder(seed=2),
        )


async def test_declaration_equals_committed_record_under_name_map(tmp_path: Path) -> None:
    """A fresh CI run of the converted ``research_sweep`` declaration equals the committed ci_mode record
    under the name map — zero divergences; the four Producer kinds still name the record, only the four
    body qualnames moved."""
    committed = bundled.record_path("research_sweep")
    new_root = tmp_path / "research_sweep"
    await Runtime(new_root).run(_research_sweep_ci())

    kinds = {
        e["payload"]["producer"]["kind"]
        for e in read_record(str(new_root))
        if e["kind"] == "substrate.ProducerStarted"
    }
    assert {"seeder", "reader", "critic", "synthesizer"} <= kinds

    diffs = all_divergences(str(committed), str(new_root), _name_map())
    assert diffs == [], f"research_sweep: {diffs}"
