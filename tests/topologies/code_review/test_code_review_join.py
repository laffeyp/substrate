# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that the code-review judge fires once, at the quorum critique."""

from __future__ import annotations

from pathlib import Path

from substrate.record.record_reader import read_record
from substrate.runtime.execution import Runtime
from substrate.topologies.code_review.ci_configuration import ci_configuration
from tests.support.trigger_firings import firings


async def test_code_review_judge_fires_once_at_the_quorum_critique(tmp_path: Path) -> None:
    await Runtime(tmp_path / "run").run(ci_configuration())
    events = list(read_record(tmp_path / "run"))
    critiques = [e for e in events if e["kind"] == "CritiquePosted"]
    fired = firings(events, "adjudicate")
    assert len(fired) == 1
    inp = fired[0]["payload"]["resolved_input"]["critiques"]
    assert inp == [e["payload"] for e in critiques if e["seq"] < fired[0]["seq"]]
    assert len(inp) >= 2
