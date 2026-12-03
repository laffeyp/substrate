# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Sprint 374 — the conversation engine and its topologies converted to frozen ``Topology``
declarations.

Stage 5, group 2 of the substrate refactor. ``conversation_topology`` now returns a frozen
``Topology`` (was a ``Callable[[TopologyBuilder], None]``), its ``Instrument`` NamedTuple is the
declaration's ``Fragment`` form, and the four demos built on it (debate, natural_conversation,
prisoners_dilemma, intel_asymmetry) return it unchanged.

The engine is shared, so FIVE committed ``ci_mode`` records are regenerated, not four: the
``natural_conversation_bare`` arm (``natural_conversation_topology(instruments=False)``) runs the
same engine. For each, the pre-conversion committed record — frozen verbatim under
``tests/support/pre374_records/<name>`` before the regeneration — and the shipped declaration run on
the real ``Runtime`` are compared with card 359's ``all_divergences`` under a committed old->new
derived-name map, and the result is ``[]``: the only differences the conversion introduces are the
derived names (round-robin Trigger ids ``after-k`` -> ``<next-speaker>-on-turn``, instrument Route
ids ``<name>-stage`` -> ``<slot>-on-<kind>``) and ``fingerprint.qualname``, all carried by the map.

The five maps are committed under ``tests/golden/name_map_*_374.json``. The golden master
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
from substrate.topologies.natural_conversation import natural_conversation_topology

# the pre-conversion committed records, frozen verbatim as the "old" side of the equivalence.
_OLD = Path(__file__).parent / "support" / "pre374_records"
_GOLDEN = Path(__file__).parent / "golden"

# every bundled topology that runs the conversation engine (hence whose record the conversion
# touches). `natural_conversation_bare` is the fifth: same engine, instruments off.
_CONVERSATION_TOPOLOGIES = [
    "debate",
    "prisoners_dilemma",
    "intel_asymmetry",
    "natural_conversation_bare",
    "natural_conversation",
]


def _name_map(name: str) -> dict[str, str]:
    return json.loads((_GOLDEN / f"name_map_{name}_374.json").read_text())


@pytest.mark.parametrize("name", _CONVERSATION_TOPOLOGIES)
async def test_declaration_equals_pre_conversion_record(name: str, tmp_path: Path) -> None:
    """For each conversation-engine topology: the shipped `Topology` declaration's events equal the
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


def test_instrument_trigger_id_equals_its_producer_kind() -> None:
    """HARD CONSTRAINT 1: `web/app/derive/structure.ts` tags an instrument by `t.id === t.starts`,
    so each instrument's Producer kind and its PerEvent Trigger's derived id must stay equal. Shown
    for the common-ground instrument of the converted natural_conversation topology."""
    topo = natural_conversation_topology(instruments=True)
    instrument_triggers = [t for t in topo.triggers if t.id == "common-ground"]
    assert len(instrument_triggers) == 1, "the common-ground instrument Trigger is present"
    t = instrument_triggers[0]
    # the Trigger id equals the Producer kind it starts — the instrument tag the UI reads.
    assert t.id == t.start.kind == "common-ground"
