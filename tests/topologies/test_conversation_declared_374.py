# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Sprint 374 — the conversation engine's declaration keeps the instrument Trigger id equal to its
Producer kind.

`web/app/derive/structure.ts` tags an instrument by `t.id === t.start.kind`, so the pair stays
equal in the converted `natural_conversation` topology. The record-level guard for every
conversation-engine topology is the golden master (`test_golden_master_18_360`).
"""

from __future__ import annotations

from substrate.topologies.natural_conversation import natural_conversation_topology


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
