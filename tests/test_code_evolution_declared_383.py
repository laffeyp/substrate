# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Sprint 383 — code_evolution converted to a frozen ``Topology`` declaration.

Stage 5, group 5 of the substrate refactor. code_evolution authors from primitives (it owns its
Spawn/Genome/Fitness vocabulary; it does not compose the best_of_n correction loop), so it converts
directly from the builder-function form to a frozen ``Topology``.

code_evolution has NO committed ``ci_mode`` record, so nothing regenerates. The guard is the
no-record old-vs-new method (cards 373 r2/r3): the pre-conversion builder is frozen verbatim in
``tests/support/pre383_code_evolution.py``, and both it and the shipped declaration run on the real
``Runtime`` with the same deterministic CI responders; card 359's ``all_divergences`` with a committed
old->new derived-name map reports zero differences. The only differences the conversion introduces are
the four Producer kinds (``seeder``/``mutator``/``evaluator``/``breeder`` -> ``seed``/``mutate``/
``evaluate``/``breed``), the three Trigger ids (``mutate``/``evaluate``/``breed`` -> ``*-on-<event>``),
the two View names (``genomes``/``fitness`` -> ``kind-buffer-*``) and ``fingerprint.qualname`` — all
carried by the map at ``tests/golden/name_map_code_evolution_383.json``.
"""

from __future__ import annotations

import json
from pathlib import Path

from substrate.api import Runtime, all_divergences, read_record
from substrate.declaration import Topology
from substrate.topologies.code_evolution import ci_responders, code_evolution_topology
from substrate.topologies.coding_flow.gate import parse_artifacts, sanitize_candidate_artifacts
from substrate.topologies.coding_flow.task import CodingTask

# the "old" side of the equivalence — the frozen pre-conversion builder form
from tests.support.pre383_code_evolution import code_evolution_topology as code_evolution_old

_GOLDEN = Path(__file__).parent / "golden"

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


def _name_map() -> dict[str, str]:
    return json.loads((_GOLDEN / "name_map_code_evolution_383.json").read_text())


def _cfg() -> dict[str, object]:
    # n=1: one slot per generation, so the two evaluator subprocess gates never race — the Fitness
    # emission order is fully determined and two independent runs are frame-identical. (With n>=2 the
    # gates race and the Fitness order is nondeterministic in BOTH forms equally — a runtime property
    # of the real-subprocess gate, not the conversion.) The loop still runs mutate -> evaluate ->
    # breed -> spawn -> evaluate -> breed -> evolve across two generations, exercising all four
    # Producers, three Triggers and two Views the map covers.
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


async def test_declaration_equals_builder_under_name_map(tmp_path: Path) -> None:
    """A fresh CI run of the converted declaration equals a fresh CI run of the frozen old builder
    under the committed name map — zero divergences; only derived names and qualnames moved."""
    old_root, new_root = tmp_path / "old", tmp_path / "new"
    await Runtime(old_root).run(
        code_evolution_old(_TASK, responders=ci_responders(_GENOME, 2), **_cfg())
    )  # type: ignore[arg-type]
    await Runtime(new_root).run(
        code_evolution_topology(_TASK, responders=ci_responders(_GENOME, 2), **_cfg())
    )

    # both runs reached the same terminal on the same genome's real cost.
    old_evolved = [e for e in read_record(str(old_root)) if e["kind"] == "Evolved"]
    new_evolved = [e for e in read_record(str(new_root)) if e["kind"] == "Evolved"]
    expected = _ast_cost_of(_GENOME)
    assert len(old_evolved) == len(new_evolved) == 1
    assert old_evolved[0]["payload"]["cost"] == new_evolved[0]["payload"]["cost"] == expected

    # the new Producer kinds name the record.
    new_kinds = {
        e["payload"]["producer"]["kind"]
        for e in read_record(str(new_root))
        if e["kind"] == "substrate.ProducerStarted"
    }
    assert {"seed", "mutate", "evaluate", "breed"} <= new_kinds

    diffs = all_divergences(str(old_root), str(new_root), _name_map())
    assert diffs == [], f"code_evolution: {diffs}"


def _ast_cost_of(genome: str) -> int:
    from substrate.topologies.code_evolution import _ast_cost

    return _ast_cost(sanitize_candidate_artifacts(parse_artifacts(genome)))
