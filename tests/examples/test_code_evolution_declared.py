# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Sprint 383 — code_evolution is a frozen ``Topology`` declaration.

code_evolution has no committed `ci_mode` record. It authors from primitives (it owns its
Spawn/Genome/Fitness vocabulary), so the declaration is checked directly: its shape, and a fresh CI
run's terminal `Evolved` cost against the genome's real AST cost.
"""

from __future__ import annotations

from pathlib import Path

from substrate.record.record_reader import read_record
from substrate.testing_support.time_budget import NO_BUDGET_US
from substrate.runtime.execution import Runtime
from substrate.topology.definition import Topology
from substrate.examples.code_evolution import ci_responders, code_evolution_topology
from substrate.topologies.coding_flow.gate import parse_artifacts, sanitize_candidate_artifacts
from tests.examples.code_evolution_task import GENOME, TASK


def _cfg() -> dict[str, object]:
    return dict(n=1, max_gens=2, patience=5, deterministic=True)


def test_code_evolution_is_a_topology() -> None:
    topo = code_evolution_topology(TASK, responders=ci_responders(GENOME, 2), **_cfg())
    assert isinstance(topo, Topology)
    assert len(topo.initial) == 1 and topo.initial[0].producer.kind == "seed"
    assert [p.kind for p in topo.producers] == ["seed", "mutate", "evaluate", "breed"]
    assert [t.id for t in topo.triggers] == [
        "mutate-on-spawn",
        "evaluate-on-genome",
        "breed-on-fitness",
    ]
    assert [v.wire_name for v in topo.views] == ["kind-buffer-genome", "kind-buffer-fitness"]


async def test_declaration_run_reaches_evolved_at_the_genomes_cost(tmp_path: Path) -> None:
    root = tmp_path / "new"
    await Runtime(root, budget_us=NO_BUDGET_US).run(
        code_evolution_topology(TASK, responders=ci_responders(GENOME, 2), **_cfg())
    )  # type: ignore[arg-type]
    events = list(read_record(str(root)))
    evolved = [e for e in events if e["kind"] == "Evolved"]
    assert len(evolved) == 1
    assert evolved[0]["payload"]["cost"] == _ast_cost_of(GENOME)
    kinds = {
        e["payload"]["producer"]["kind"] for e in events if e["kind"] == "substrate.ProducerStarted"
    }
    assert {"seed", "mutate", "evaluate", "breed"} <= kinds


def _ast_cost_of(genome: str) -> int:
    from substrate.examples.code_evolution import _ast_cost

    return _ast_cost(sanitize_candidate_artifacts(parse_artifacts(genome)))
