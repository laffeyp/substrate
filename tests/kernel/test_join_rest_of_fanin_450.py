# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Sprint 450 — research_sweep, code_review and code_evolution build their fan-in with `Join`.

Observation: each gated producer (critic / breeder) fires once at the nth item, with the items
the inline arithmetic gave it. The grouped case (code_evolution) fires once per generation at that
generation's nth fitness.
"""

from __future__ import annotations

from pathlib import Path

from substrate.kernel.log.record_reader import read_record
from substrate.kernel.runtime import Runtime
from substrate.topologies import _research_sweep_ci
from substrate.topologies.code_evolution import ci_responders, code_evolution_topology
from tests.support.code_evolution_task import GENOME, TASK
from tests.support.trigger_firings import firings


async def test_research_sweep_critic_fires_once_at_the_nth_finding(tmp_path: Path) -> None:
    await Runtime(tmp_path / "run").run(_research_sweep_ci())
    events = list(read_record(tmp_path / "run"))
    findings = [e for e in events if e["kind"] == "Finding"]
    fired = firings(events, "critique")
    assert len(findings) >= 2 and len(fired) == 1
    assert findings[-1]["seq"] < fired[0]["seq"]
    assert fired[0]["payload"]["resolved_input"] == {"findings": [e["payload"] for e in findings]}


async def test_code_evolution_breeder_fires_once_per_generation_at_its_nth_fitness(
    tmp_path: Path,
) -> None:
    n = 2
    topo = code_evolution_topology(
        TASK,
        responders=ci_responders(GENOME, n),
        n=n,
        max_gens=3,
        patience=5,
        deterministic=True,
    )
    await Runtime(tmp_path / "run").run(topo)
    events = list(read_record(tmp_path / "run"))
    fitness = [e for e in events if e["kind"] == "Fitness"]
    fired = firings(events, "breed-on-fitness")
    gens = sorted({e["payload"]["gen"] for e in fitness})
    assert len(gens) >= 2 and len(fired) == len(gens)  # once per generation
    for gen, firing in zip(gens, fired, strict=True):
        this_gen = [e for e in fitness if e["payload"]["gen"] == gen]
        assert len(this_gen) == n
        # fires on that generation's nth fitness, and on no other
        assert this_gen[-1]["seq"] < firing["seq"]
        assert firing["payload"]["resolved_input"]["gen"] == gen
