# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the declared SWE-bench repair topology against its committed record and its reruns."""

from __future__ import annotations

import json
from pathlib import Path

from substrate.record.record_reader import read_record
from substrate.runtime.execution import Runtime
from substrate.record.projections.divergence import all_divergences
from substrate.topology.definition import Topology
from research.swebench.solver.ci_configuration import swebench_repair_ci

_NAME_MAP = Path(__file__).parent / "name_map_swebench_repair_384.json"


def _name_map() -> dict[str, str]:
    return json.loads(_NAME_MAP.read_text())


def test_swebench_repair_is_a_topology_composing_the_fragment() -> None:
    topo = swebench_repair_ci()
    assert isinstance(topo, Topology)
    assert len(topo.initial) == 1 and topo.initial[0].producer.kind == "localizer"
    kinds = [p.kind for p in topo.producers]
    assert kinds == ["localizer", "seeder", "drafter", "validator", "judge", "selector", "outcome"]
    assert {"seeder", "drafter", "validator", "judge"} <= set(kinds)


async def test_declaration_equals_committed_record_under_name_map(
    tmp_path: Path, research_root: Path
) -> None:
    committed = research_root / "swebench" / "solver" / "records" / "ci_mode.record"
    new_root = tmp_path / "swebench_repair"
    await Runtime(new_root).run(swebench_repair_ci())

    started = {
        e["payload"]["producer"]["kind"]
        for e in read_record(str(new_root))
        if e["kind"] == "substrate.ProducerStarted"
    }
    assert {"localizer", "seeder", "drafter", "validator", "judge", "outcome"} <= started

    diffs = all_divergences(str(committed), str(new_root), _name_map())
    assert diffs == [], f"swebench_repair: {diffs}"


async def test_slot_order_determinism_is_reproducible(tmp_path: Path) -> None:
    roots = []
    for i in range(3):
        root = tmp_path / f"run{i}"
        await Runtime(root).run(swebench_repair_ci())
        roots.append(root)
    for other in roots[1:]:
        assert all_divergences(str(roots[0]), str(other), {}) == []
