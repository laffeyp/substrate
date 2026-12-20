# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that a CI run of the code_review declaration matches its record under a name map."""

from __future__ import annotations

import json
from pathlib import Path

from substrate.record.record_reader import read_record
from substrate.runtime.execution import Runtime
from substrate.record.projections.divergence import all_divergences
from example_topologies.code_review.ci_configuration import RECORDS, ci_mode_topology

_GOLDEN = Path(__file__).parent.parent.parent / "golden"


def _name_map(stem: str) -> dict[str, str]:
    return json.loads((_GOLDEN / f"name_map_{stem}_379.json").read_text())


async def test_code_review_declaration_equals_committed_record(tmp_path: Path) -> None:
    committed = RECORDS / "ci_mode.record"
    new_root = tmp_path / "code_review"
    await Runtime(new_root).run(ci_mode_topology())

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
