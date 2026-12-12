# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Sprint 384 — swebench_repair converted to compose ``best_of_n_fragment``.

Stage 5, group 5 (the last conversion). ``swebench_repair_topology`` was the only bespoke builder in
group 5: a ``topo(b)`` running the pre-phase (LOCALIZE) and post-phase (SELECT + OUTCOME) around a call
to the ``best_of_n_correction`` builder. It is now a frozen ``Topology`` composing ``best_of_n_fragment``
(card 380) for the loop, with the pre/post phases declared from typed parts.

``swebench_repair`` has a committed ``ci_mode`` record, so the equivalence compares a fresh CI run of
the converted declaration against the OLD committed record under a committed old->new name map (card
359's ``all_divergences``). The conversion moves only each Producer's ``fingerprint.qualname`` — every
factory ``<lambda>`` becomes the body function the declaration composes from — so the map carries exactly
those seven qualname renames. The seven Producer kinds (``localizer`` / ``seeder`` / ``drafter`` /
``validator`` / ``judge`` / ``selector`` / ``outcome``), the seven Trigger ids (``seed`` / ``draft`` /
``validate`` / ``judge`` / ``selector`` / ``outcome-ok`` / ``outcome-fail``) and the four Views are
pinned to the committed record's names, so nothing else moves. Card 363's slot-ordering determinism
(the gate in ``repair_validate_factory``, unchanged) is preserved: a fresh CI run is reproducible.

The map is committed under ``tests/golden/name_map_swebench_repair_384.json``.
"""

from __future__ import annotations

import json
from pathlib import Path

from substrate.kernel.log.record_reader import read_record
from substrate.kernel.runtime import Runtime
from substrate.record_views.divergence import all_divergences
from substrate.kernel.topology import Topology
from research.swebench.solver.ci_configuration import swebench_repair_ci

_GOLDEN = Path(__file__).parent.parent.parent / "golden"
_COMMITTED_RECORD = (
    Path(__file__).parent.parent.parent.parent
    / "research"
    / "swebench"
    / "solver"
    / "records"
    / "ci_mode.record"
)


def _name_map() -> dict[str, str]:
    return json.loads((_GOLDEN / "name_map_swebench_repair_384.json").read_text())


def test_swebench_repair_is_a_topology_composing_the_fragment() -> None:
    """The converted topology returns a frozen ``Topology`` (not a builder callback), with the
    localizer as its run-start Initial and the four loop kinds from the Fragment present."""
    topo = swebench_repair_ci()
    assert isinstance(topo, Topology)
    assert len(topo.initial) == 1 and topo.initial[0].producer.kind == "localizer"
    kinds = [p.kind for p in topo.producers]
    assert kinds == ["localizer", "seeder", "drafter", "validator", "judge", "selector", "outcome"]
    # the loop's four kinds are the Fragment's — present between the pre- and post-phase producers.
    assert {"seeder", "drafter", "validator", "judge"} <= set(kinds)


async def test_declaration_equals_committed_record_under_name_map(tmp_path: Path) -> None:
    """A fresh CI run of the converted ``swebench_repair`` declaration equals the committed ci_mode
    record under the name map — zero divergences; only the seven ``fingerprint.qualname`` strings move."""
    committed = _COMMITTED_RECORD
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
    """Card 363's determinism holds under the conversion: three fresh CI runs are pairwise identical
    (empty name map — same topology, so even the qualnames match run-to-run)."""
    roots = []
    for i in range(3):
        root = tmp_path / f"run{i}"
        await Runtime(root).run(swebench_repair_ci())
        roots.append(root)
    for other in roots[1:]:
        assert all_divergences(str(roots[0]), str(other), {}) == []
