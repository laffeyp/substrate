# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Sprint 387 — tool_loop converted from the builder form to a frozen ``Topology``.

Stage 5, group 7. ``tool_loop_topology`` was a ``topo(b)`` builder with author-typed string names
(``model`` / ``tool`` Producer kinds, ``run-tool`` / ``continue`` / ``wrap-up`` Trigger ids, the
``results`` View). It is now a frozen ``Topology`` built from typed parts: the ``model`` Producer
kind derives from its body; the ``tool`` Producer uses the declaration's ``state=`` form (card 388)
so its ``prev_write`` anti-spin guard persists across the run's firings; the ``tool`` kind, the
three Trigger ids and the ``results`` View are pinned to the committed record's names via
``_Vocab``.

The conversion moves only each Producer's ``fingerprint.qualname`` — every factory ``<lambda>``
becomes the body function the declaration composes from (``model`` and ``run_tool``) — so the
committed old->new name map carries exactly those two qualname renames. A fresh CI run of the
converted declaration equals the OLD committed ci_mode record under that map: zero divergences.

The map is committed under ``tests/golden/name_map_tool_loop_387.json``.
"""

from __future__ import annotations

import json
from pathlib import Path

import substrate.examples
from substrate.record.record_reader import read_record
from substrate.runtime.execution import Runtime
from substrate.record.projections.divergence import all_divergences
from substrate.topology.definition import Topology
from substrate.topologies.tool_loop.tool_runner import tool_runner
from tests.support.tool_loop import scripted_loop
from substrate.topologies.tool_loop.events import FinalAnswer, ToolCall, ToolResult

_GOLDEN = Path(__file__).parent.parent.parent / "golden"
_COMMITTED = (
    Path(substrate.examples.__file__).resolve().parent / "tool_loop" / "records" / "ci_mode.record"
)


def _name_map() -> dict[str, str]:
    return json.loads((_GOLDEN / "name_map_tool_loop_387.json").read_text())


def test_tool_loop_is_a_topology_built_from_typed_parts() -> None:
    topo = scripted_loop()
    assert isinstance(topo, Topology)
    assert [p.kind for p in topo.producers] == ["model", "tool"]
    assert [t.id for t in topo.triggers] == ["run-tool", "continue", "wrap-up"]
    assert [v.wire_name for v in topo.views] == ["results"]
    assert len(topo.initial) == 1 and topo.initial[0].producer.kind == "model"


def test_tool_producer_uses_state_for_prev_write() -> None:
    producers = {p.kind: p for p in scripted_loop().producers}
    assert producers["tool"].state is not None
    assert producers["model"].state is None


def test_session_imports_still_resolve() -> None:
    assert callable(tool_runner)
    inner = tool_runner({})
    assert callable(inner)
    assert (ToolCall.__name__, ToolResult.__name__, FinalAnswer.__name__) == (
        "ToolCall",
        "ToolResult",
        "FinalAnswer",
    )


async def test_declaration_equals_committed_record_under_name_map(tmp_path: Path) -> None:
    new_root = tmp_path / "tool_loop"
    await Runtime(new_root).run(scripted_loop())

    started = {
        e["payload"]["producer"]["kind"]
        for e in read_record(str(new_root))
        if e["kind"] == "substrate.ProducerStarted"
    }
    assert {"model", "tool"} <= started

    diffs = all_divergences(str(_COMMITTED), str(new_root), _name_map())
    assert diffs == [], f"tool_loop: {diffs}"


async def test_run_is_reproducible(tmp_path: Path) -> None:
    roots = []
    for i in range(3):
        root = tmp_path / f"run{i}"
        await Runtime(root).run(scripted_loop())
        roots.append(root)
    for other in roots[1:]:
        assert all_divergences(str(roots[0]), str(other), {}) == []
