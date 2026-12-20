# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the parts of best of N that a Topology which includes it can rely on."""

from example_topologies.best_of_n import BestOfN


async def _no_event(_given):
    return
    yield


def test_the_engine_names_its_parts_and_starts_none():
    engine = BestOfN(n=2, max_rounds=1, draft_body=_no_event, validate_body=_no_event)

    assert [producer.kind for producer in engine.producers] == [
        "seeder",
        "drafter",
        "validator",
        "judge",
    ]
    assert [trigger.id for trigger in engine.triggers] == ["draft", "validate", "judge"]
    assert [view.wire_name for view in engine.views] == ["verdicts"]
    assert engine.initial == ()
