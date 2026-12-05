# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Sprint 450 — research_sweep, code_review and code_evolution build their fan-in with `Join`.

Observation: each gated producer (critic / judge / breeder) fires once at the nth item, with the
items the inline arithmetic gave it. The grouped case (code_evolution) fires once per generation
at that generation's nth fitness. Unit: the whole-View key (no `key`) is one group over the View
in arrival order, and a typed View (`kind_buffer`, Struct items) groups with a payload-mapping key.
"""

from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace
from typing import Any

from substrate.kernel.log.record import read_record
from substrate.kernel.runtime import Runtime
from substrate.kernel.trigger import Ctx
from substrate.joins import Join
from substrate.topologies import _code_review, _research_sweep_ci
from substrate.topologies.code_evolution import ci_responders, code_evolution_topology
from substrate.topologies.code_review import CRITIQUES
from tests.topologies.test_code_evolution_declared_383 import _GENOME, _TASK


def _fired(events: list[dict[str, Any]], trigger_id: str) -> list[dict[str, Any]]:
    return [
        e
        for e in events
        if e["kind"] == "substrate.TriggerFired" and e["payload"]["trigger_id"] == trigger_id
    ]


def test_whole_view_join_is_one_group_in_view_order() -> None:
    items = [{"i": 0}, {"i": 1}, {"i": 2}]
    ctx = SimpleNamespace(
        views={"critiques": SimpleNamespace(value=lambda: items)},
        event=SimpleNamespace(payload=items[-1]),
        staged={},
    )
    j = Join(on=dict, view=CRITIQUES, count=3)
    assert j.group(ctx) == items
    assert j.ready(ctx)
    assert not Join(on=dict, view=CRITIQUES, count=4).ready(ctx)
    assert j.group_in(Ctx(ctx, dict)) == items


async def test_research_sweep_critic_fires_once_at_the_nth_finding(tmp_path: Path) -> None:
    await Runtime(tmp_path / "run").run(_research_sweep_ci())
    events = list(read_record(tmp_path / "run"))
    findings = [e for e in events if e["kind"] == "Finding"]
    fired = _fired(events, "critique")
    assert len(findings) >= 2 and len(fired) == 1
    assert findings[-1]["seq"] < fired[0]["seq"]
    assert fired[0]["payload"]["resolved_input"] == {"findings": [e["payload"] for e in findings]}


async def test_code_review_judge_fires_once_at_the_quorum_critique(tmp_path: Path) -> None:
    await Runtime(tmp_path / "run").run(_code_review())
    events = list(read_record(tmp_path / "run"))
    critiques = [e for e in events if e["kind"] == "CritiquePosted"]
    fired = _fired(events, "adjudicate")
    assert len(fired) == 1
    inp = fired[0]["payload"]["resolved_input"]["critiques"]
    assert inp == [e["payload"] for e in critiques if e["seq"] < fired[0]["seq"]]
    assert len(inp) >= 2


async def test_code_evolution_breeder_fires_once_per_generation_at_its_nth_fitness(
    tmp_path: Path,
) -> None:
    n = 2
    topo = code_evolution_topology(
        _TASK,
        responders=ci_responders(_GENOME, n),
        n=n,
        max_gens=3,
        patience=5,
        deterministic=True,
    )
    await Runtime(tmp_path / "run").run(topo)
    events = list(read_record(tmp_path / "run"))
    fitness = [e for e in events if e["kind"] == "Fitness"]
    fired = _fired(events, "breed-on-fitness")
    gens = sorted({e["payload"]["gen"] for e in fitness})
    assert len(gens) >= 2 and len(fired) == len(gens)  # once per generation
    for gen, firing in zip(gens, fired, strict=True):
        this_gen = [e for e in fitness if e["payload"]["gen"] == gen]
        assert len(this_gen) == n
        # fires on that generation's nth fitness, and on no other
        assert this_gen[-1]["seq"] < firing["seq"]
        assert firing["payload"]["resolved_input"]["gen"] == gen
