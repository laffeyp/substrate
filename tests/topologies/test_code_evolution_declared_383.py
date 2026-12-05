# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Sprint 383 — code_evolution is a frozen ``Topology`` declaration.

code_evolution has no committed `ci_mode` record. It authors from primitives (it owns its
Spawn/Genome/Fitness vocabulary), so the declaration is checked directly: its shape, and a fresh CI
run's terminal `Evolved` cost against the genome's real AST cost.
"""

from __future__ import annotations

from pathlib import Path

from substrate.kernel.log.record import read_record
from substrate.kernel.runtime import Runtime
from substrate.kernel.topology import Topology
from substrate.topologies.code_evolution import ci_responders, code_evolution_topology
from substrate.topologies.coding_flow.gate import parse_artifacts, sanitize_candidate_artifacts
from substrate.topologies.coding_flow.task import CodingTask

# the same deterministic genome + task the wiring smoke test uses: a fixed correct candidate, so the
# whole loop (mutate -> evaluate -> select -> terminate) is reproducible in OUTCOME without a model.
_GENOME = "# path: inc.py\n```python\ndef f(x: int) -> int:\n    return x + 1\n```\n"
_TASK = CodingTask(
    name="inc",
    spec="Write `def f(x: int) -> int` in inc.py.",
    gate="ruff check . && mypy --strict . && python -m pytest -c /dev/null -q",
    fixtures={
        "test_dev.py": "from inc import f\n\n\ndef test_inc() -> None:\n    assert f(1) == 2\n"
    },
    ci_good="",
    ci_bad="",
)


def _cfg() -> dict[str, object]:
    # n=1: one slot per generation, so the evaluator subprocess gates never race — the Fitness
    # emission order is fully determined. The loop still runs mutate -> evaluate -> breed -> spawn ->
    # evaluate -> breed -> evolve across two generations, exercising all four Producers.
    return dict(n=1, max_gens=2, patience=5, deterministic=True)


def test_code_evolution_is_a_topology() -> None:
    """The converted application returns a frozen ``Topology`` (not a builder callback), with the
    seeder as its run-start Initial and no author-typed part names."""
    topo = code_evolution_topology(_TASK, responders=ci_responders(_GENOME, 2), **_cfg())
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
    """A fresh CI run of the declaration ends in one `Evolved` whose cost is the genome's real AST
    cost, and the four Producer kinds name the record."""
    root = tmp_path / "new"
    await Runtime(root).run(
        code_evolution_topology(_TASK, responders=ci_responders(_GENOME, 2), **_cfg())
    )  # type: ignore[arg-type]
    events = list(read_record(str(root)))
    evolved = [e for e in events if e["kind"] == "Evolved"]
    assert len(evolved) == 1
    assert evolved[0]["payload"]["cost"] == _ast_cost_of(_GENOME)
    kinds = {
        e["payload"]["producer"]["kind"] for e in events if e["kind"] == "substrate.ProducerStarted"
    }
    assert {"seed", "mutate", "evaluate", "breed"} <= kinds


def _ast_cost_of(genome: str) -> int:
    from substrate.topologies.code_evolution import _ast_cost

    return _ast_cost(sanitize_candidate_artifacts(parse_artifacts(genome)))
