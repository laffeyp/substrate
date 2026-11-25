# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Sprint 380 — best_of_n_verified converted to compose ``best_of_n_fragment``.

Stage 5, group 5 of the substrate refactor. ``best_of_n`` grows a declaration ``Fragment`` form
(``best_of_n_fragment``) beside the unchanged ``best_of_n_correction(b, ...)`` builder; swebench_repair
keeps calling the old builder (Strangler Fig), so only best_of_n_verified converts and only its one
record changes.

best_of_n_verified has a committed ``ci_mode`` record, so the equivalence compares a fresh CI run of
the converted declaration against the OLD committed record under a committed old->new name map
(card 359's ``all_divergences``). The conversion moves only ``fingerprint.qualname`` — each producer
factory ``<lambda>`` becomes the body function the Fragment composes from — so the map carries exactly
those four qualname renames. The four Producer kinds (``seeder`` / ``drafter`` / ``validator`` /
``judge``), the three Trigger ids (``draft`` / ``validate`` / ``judge``) and the ``verdicts`` View are
pinned to the committed record's names, so nothing else moves.

The map is committed under ``tests/golden/name_map_best_of_n_verified_380.json``.
"""

from __future__ import annotations

import json
from pathlib import Path

from substrate.api import Runtime, all_divergences, read_record
from substrate.declaration import Fragment, Topology
from substrate.topologies import bundled
from substrate.topologies.bundled import _best_of_n_verified_ci

_GOLDEN = Path(__file__).parent / "golden"


def _name_map() -> dict[str, str]:
    return json.loads((_GOLDEN / "name_map_best_of_n_verified_380.json").read_text())


def test_best_of_n_fragment_returns_a_fragment_of_bodies() -> None:
    """``best_of_n_fragment`` is a declaration ``Fragment`` built from bodies: the four loop Producer
    kinds (pinned) and the three Triggers, no initial and no termination (the caller sets both)."""
    from substrate.topologies.best_of_n import best_of_n_fragment

    async def _draft(_inp: object) -> object:  # a throwaway body — only the shape is under test
        yield None

    async def _validate(_inp: object) -> object:
        yield None

    frag = best_of_n_fragment(
        n=2,
        max_rounds=1,
        draft_body=_draft,  # type: ignore[arg-type]
        validate_body=_validate,  # type: ignore[arg-type]
        deterministic=True,
    )
    assert isinstance(frag, Fragment)
    assert [p.kind for p in frag.producers] == ["seeder", "drafter", "validator", "judge"]
    assert [t.id for t in frag.triggers] == ["draft", "validate", "judge"]
    assert [v.wire_name for v in frag.views] == ["verdicts"]


def test_best_of_n_verified_is_a_topology_composing_the_fragment() -> None:
    """The converted application returns a frozen ``Topology`` (not a builder callback), with the
    seeder as its run-start Initial."""
    topo = _best_of_n_verified_ci()
    assert isinstance(topo, Topology)
    assert len(topo.initial) == 1 and topo.initial[0].producer.kind == "seeder"


async def test_best_of_n_correction_builder_is_unchanged() -> None:
    """The old builder function stays — swebench_repair keeps calling it until its own card."""
    from substrate.topologies.best_of_n import best_of_n_correction

    assert callable(best_of_n_correction)


async def test_declaration_equals_committed_record_under_name_map(tmp_path: Path) -> None:
    """A fresh CI run of the converted ``best_of_n_verified`` declaration equals the committed
    ci_mode record under the name map — zero divergences; the four loop kinds still name the record."""
    committed = bundled.record_path("best_of_n_verified")
    new_root = tmp_path / "best_of_n_verified"
    await Runtime(new_root).run(_best_of_n_verified_ci())

    kinds = {
        e["payload"]["producer"]["kind"]
        for e in read_record(str(new_root))
        if e["kind"] == "substrate.ProducerStarted"
    }
    assert {"seeder", "drafter", "validator", "judge"} <= kinds

    diffs = all_divergences(str(committed), str(new_root), _name_map())
    assert diffs == [], f"best_of_n_verified: {diffs}"
