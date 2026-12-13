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
    topo = natural_conversation_topology(instruments=True)
    instrument_triggers = [t for t in topo.triggers if t.id == "common-ground"]
    assert len(instrument_triggers) == 1, "the common-ground instrument Trigger is present"
    t = instrument_triggers[0]
    assert t.id == t.start.kind == "common-ground"
