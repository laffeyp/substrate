# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Sprint 450 — code_evolution builds its fan-in with `Join`.

Observation: the breeder fires once per generation at that generation's nth fitness, with the items
the inline arithmetic gave it.
"""

from __future__ import annotations

from pathlib import Path

from substrate.kernel.log.record_reader import read_record
from substrate.kernel.runtime import Runtime
from examples.code_evolution import ci_responders, code_evolution_topology
from examples.tests.code_evolution_task import GENOME, TASK
from tests.support.trigger_firings import firings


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
    assert [e["payload"] for e in events if e["kind"] == "substrate.ProducerFailed"] == []
    fitness = [e for e in events if e["kind"] == "Fitness"]
    fired = firings(events, "breed-on-fitness")
    gens = sorted({e["payload"]["gen"] for e in fitness})
    assert len(gens) >= 2 and len(fired) == len(gens)
    for gen, firing in zip(gens, fired, strict=True):
        this_gen = [e for e in fitness if e["payload"]["gen"] == gen]
        assert len(this_gen) == n
        assert this_gen[-1]["seq"] < firing["seq"]
        assert firing["payload"]["resolved_input"]["gen"] == gen
