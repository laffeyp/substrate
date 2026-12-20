# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that a fresh CI-mode run of the code_review pattern matches its committed record."""

from __future__ import annotations

from pathlib import Path

from example_topologies.code_review.ci_configuration import RECORDS, ci_mode_topology
from substrate_testing.time_budget import run_as_recorded
from substrate.record.projections.divergence import all_divergences, first_divergence


async def test_fresh_ci_run_matches_committed_record(tmp_path: Path) -> None:
    assert (RECORDS / "ci_mode.record").exists(), (
        f"code_review: committed record missing at {RECORDS / 'ci_mode.record'}"
    )

    envelopes = await run_as_recorded(tmp_path / "code_review-fresh", ci_mode_topology)

    diffs = all_divergences(envelopes, RECORDS / "ci_mode.record", {})
    first = first_divergence(envelopes, RECORDS / "ci_mode.record")
    assert (diffs == []) == (first is None), (
        f"code_review: comparator and first_divergence disagree — "
        f"all_divergences={[(d.seq, d.field) for d in diffs]}, first_divergence={first}"
    )
    assert diffs == [], (
        f"code_review: fresh ci_mode run diverges from its committed record at "
        f"{[(d.seq, d.field) for d in diffs]} (first at seq {first})"
    )
