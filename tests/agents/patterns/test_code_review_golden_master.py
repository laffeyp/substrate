# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Sprint 360 — a fresh CI-mode run of the code_review pattern matches its committed record."""

from __future__ import annotations

from pathlib import Path

from substrate.topologies.code_review.ci_configuration import RECORD, ci_configuration
from substrate.testing_support.time_budget import run_as_recorded
from substrate.record.projections.divergence import all_divergences, first_divergence


async def test_fresh_ci_run_matches_committed_record(tmp_path: Path) -> None:
    assert RECORD.exists(), f"code_review: committed record missing at {RECORD}"

    envelopes = await run_as_recorded(tmp_path / "code_review-fresh", ci_configuration)

    diffs = all_divergences(envelopes, RECORD, {})
    first = first_divergence(envelopes, RECORD)
    assert (diffs == []) == (first is None), (
        f"code_review: comparator and first_divergence disagree — "
        f"all_divergences={[(d.seq, d.field) for d in diffs]}, first_divergence={first}"
    )
    assert diffs == [], (
        f"code_review: fresh ci_mode run diverges from its committed record at "
        f"{[(d.seq, d.field) for d in diffs]} (first at seq {first})"
    )
