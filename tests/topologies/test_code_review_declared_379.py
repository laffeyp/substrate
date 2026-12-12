# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Sprint 379 — code_review and fanout_review converted to frozen ``Topology`` declarations.

Stage 5, group 4 of the substrate refactor. Both topologies have a committed ``ci_mode`` record,
so the equivalence compares a fresh CI run of the converted declaration against the OLD committed
record under a committed old->new derived-name map (card 359's ``all_divergences``): the only
differences the conversion introduces are ``fingerprint.qualname`` (the factory ``<lambda>`` becomes
the body function it returned), all carried by the map. The reviewer kinds (``reviewer-<role>``),
the ``judge`` kind, the ``critiques`` View and the ``adjudicate`` Trigger id are unchanged, so the
maps carry only the qualnames.

fanout_review composes code_review's declaration as a ``Fragment`` (``Topology.as_fragment()``),
carrying over its reviewer initials and termination and adding only the ``subject`` Producer — so
converting code_review changes fanout_review's record too; both are checked here.

The two maps are committed under ``tests/golden/name_map_{code_review,fanout_review}_379.json``.
"""

from __future__ import annotations

import json
from pathlib import Path

from substrate.kernel.log.record_reader import read_record
from substrate.kernel.runtime import Runtime
from substrate.record_views.divergence import all_divergences
from substrate import topologies as bundled
from substrate.topologies import _code_review, _fanout_review_ci

_GOLDEN = Path(__file__).parent.parent / "golden"


def _name_map(stem: str) -> dict[str, str]:
    return json.loads((_GOLDEN / f"name_map_{stem}_379.json").read_text())


async def test_code_review_declaration_equals_committed_record(tmp_path: Path) -> None:
    """A fresh CI run of the converted ``code_review`` declaration equals the committed ci_mode
    record under the code_review name map — zero divergences."""
    committed = bundled.record_path("code_review")
    new_root = tmp_path / "code_review"
    await Runtime(new_root).run(_code_review())

    # the five reviewer kinds are a contract and must still name the record
    kinds = {
        e["payload"]["producer"]["kind"]
        for e in read_record(str(new_root))
        if e["kind"] == "substrate.ProducerStarted"
    }
    assert {
        "reviewer-security",
        "reviewer-performance",
        "reviewer-style",
        "reviewer-correctness",
        "reviewer-clarity",
        "judge",
    } <= kinds

    diffs = all_divergences(str(committed), str(new_root), _name_map("code_review"))
    assert diffs == [], f"code_review: {diffs}"


async def test_fanout_review_declaration_equals_committed_record(tmp_path: Path) -> None:
    """A fresh CI run of the converted ``fanout_review`` declaration — which composes code_review's
    declaration as a Fragment — equals the committed ci_mode record under the fanout_review name
    map; zero divergences."""
    committed = bundled.record_path("fanout_review")
    new_root = tmp_path / "fanout_review"
    await Runtime(new_root).run(_fanout_review_ci())

    kinds = {
        e["payload"]["producer"]["kind"]
        for e in read_record(str(new_root))
        if e["kind"] == "substrate.ProducerStarted"
    }
    assert "subject" in kinds and "reviewer-security" in kinds  # subject composed with the panel

    diffs = all_divergences(str(committed), str(new_root), _name_map("fanout_review"))
    assert diffs == [], f"fanout_review: {diffs}"
