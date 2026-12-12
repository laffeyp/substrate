# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Sprint 382 — coding_flow is a frozen ``Topology`` composing ``best_of_n_fragment``.

coding_flow has no committed `ci_mode` record; its multi-candidate OUTCOME behaviour is covered by
`tests/agents/patterns/test_coding_flow.py`. The four Producer kinds, three Trigger ids and the
`verdicts` View are pinned to the committed names.
"""

from __future__ import annotations

from substrate.kernel.topology import Topology
from substrate.agents.patterns.coding_flow import ci_responders, coding_flow_topology
from substrate.agents.patterns.coding_flow.task import kvstore_task


def test_coding_flow_is_a_topology_composing_the_fragment() -> None:
    """The converted topology returns a frozen ``Topology`` (not a builder callback), composing the
    four loop kinds with the seeder as its run-start Initial."""
    topo = coding_flow_topology(kvstore_task(), responders=ci_responders(kvstore_task(), 1), n=1)
    assert isinstance(topo, Topology)
    assert [p.kind for p in topo.producers] == ["seeder", "drafter", "validator", "judge"]
    assert [t.id for t in topo.triggers] == ["draft", "validate", "judge"]
    assert [v.wire_name for v in topo.views] == ["verdicts"]
    assert len(topo.initial) == 1 and topo.initial[0].producer.kind == "seeder"
