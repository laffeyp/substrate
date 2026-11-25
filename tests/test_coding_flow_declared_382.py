# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Sprint 382 — coding_flow converted to compose ``best_of_n_fragment``.

Stage 5, group 5 of the substrate refactor. ``coding_flow_topology`` becomes a frozen ``Topology``
that composes the shared ``best_of_n_fragment`` loop (card 380), supplying coding_flow's own drafter,
validator and judge BODIES.

coding_flow has NO committed ``ci_mode`` record (it is not a bundled ci topology — its gate is a real
subprocess, so the run as a whole is not replay-deterministic), so nothing regenerates. The guard is
the no-record method cards 373/379 used: the pre-conversion builder, frozen verbatim at
``tests/support/pre382_coding_flow.py``, and the shipped declaration BOTH run on the real ``Runtime``,
and card 359's ``all_divergences`` with the committed old->new name map reports zero differences — the
only differences the conversion introduces are the four Producer ``fingerprint.qualname`` renames (each
factory ``<lambda>`` becomes the body function the Fragment composes from), all carried by the map. The
four Producer kinds (``seeder`` / ``drafter`` / ``validator`` / ``judge``), the three Trigger ids
(``draft`` / ``validate`` / ``judge``) and the ``verdicts`` View are pinned to the committed names, so
nothing else moves.

The equivalence runs with ``n=1``: a single candidate per round means the validator's real-subprocess
gate introduces no inter-candidate ordering race, so the two runs' frame sequences are identical (the
Verdict payload is already normalized byte-stable by ``gate._normalize``). The CI responder's single
slot drafts the known-GOOD candidate, so round 1 reaches Solved. coding_flow's multi-candidate
OUTCOME behaviour is covered by ``tests/test_coding_flow.py``.

The map is committed under ``tests/golden/name_map_coding_flow_382.json``.
"""

from __future__ import annotations

import json
from pathlib import Path

from substrate.api import Runtime, all_divergences, read_record
from substrate.declaration import Topology
from substrate.topologies.coding_flow import ci_responders, coding_flow_topology
from substrate.topologies.coding_flow.task import kvstore_task

# the pre-conversion builder form (frozen verbatim), the "old" side of the equivalence
from tests.support.pre382_coding_flow import coding_flow_topology as coding_flow_old

_GOLDEN = Path(__file__).parent / "golden"


def _name_map() -> dict[str, str]:
    return json.loads((_GOLDEN / "name_map_coding_flow_382.json").read_text())


def test_coding_flow_is_a_topology_composing_the_fragment() -> None:
    """The converted topology returns a frozen ``Topology`` (not a builder callback), composing the
    four loop kinds with the seeder as its run-start Initial."""
    topo = coding_flow_topology(kvstore_task(), responders=ci_responders(kvstore_task(), 1), n=1)
    assert isinstance(topo, Topology)
    assert [p.kind for p in topo.producers] == ["seeder", "drafter", "validator", "judge"]
    assert [t.id for t in topo.triggers] == ["draft", "validate", "judge"]
    assert [v.wire_name for v in topo.views] == ["verdicts"]
    assert len(topo.initial) == 1 and topo.initial[0].producer.kind == "seeder"


def test_pre382_builder_is_a_callback() -> None:
    """The frozen snapshot is the pre-conversion builder-function form — the 'old' side."""
    topo = coding_flow_old(kvstore_task(), responders=ci_responders(kvstore_task(), 1), n=1)
    assert callable(topo) and not isinstance(topo, Topology)


async def test_declaration_equals_builder_under_name_map(tmp_path: Path) -> None:
    """A fresh CI run of the converted declaration equals the frozen builder's run under the committed
    name map — zero divergences. ``n=1`` so the real gate's timing can't reorder frames; the single
    slot drafts the good candidate so both reach Solved on round 1."""
    task = kvstore_task()
    old_root, new_root = tmp_path / "old", tmp_path / "new"
    await Runtime(old_root).run(coding_flow_old(task, responders=ci_responders(task, 1), n=1))
    await Runtime(new_root).run(coding_flow_topology(task, responders=ci_responders(task, 1), n=1))

    # both runs reached the same outcome on the record, and through the four pinned loop kinds
    for root in (old_root, new_root):
        events = list(read_record(str(root)))
        assert [e for e in events if e["kind"] == "Solved"], f"{root}: expected Solved"
        kinds = {
            e["payload"]["producer"]["kind"]
            for e in events
            if e["kind"] == "substrate.ProducerStarted"
        }
        assert {"seeder", "drafter", "validator", "judge"} <= kinds

    diffs = all_divergences(str(old_root), str(new_root), _name_map())
    assert diffs == [], f"coding_flow: {diffs}"
