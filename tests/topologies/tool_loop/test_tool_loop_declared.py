# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that tool_loop is a Topology of typed parts whose runs are all alike."""

from __future__ import annotations

from pathlib import Path

from substrate.runtime.execution import Runtime
from substrate.record.projections.divergence import all_divergences
from substrate.topology.definition import Topology
from substrate.topologies.tool_loop.tool_runner import tool_runner
from tests.support.tool_loop import scripted_loop
from substrate.topologies.tool_loop.events import FinalAnswer, ToolCall, ToolResult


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


async def test_run_is_reproducible(tmp_path: Path) -> None:
    roots = []
    for i in range(3):
        root = tmp_path / f"run{i}"
        await Runtime(root).run(scripted_loop())
        roots.append(root)
    for other in roots[1:]:
        assert all_divergences(str(roots[0]), str(other), {}) == []
