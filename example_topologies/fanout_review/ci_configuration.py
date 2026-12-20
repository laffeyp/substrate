# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The fan-out review with stand-in Responders and a fixed change, and its record's folder."""

from __future__ import annotations

from pathlib import Path
from typing import Unpack

from example_topologies.code_review.ci_configuration import stand_in_judge, stand_in_reviewers
from substrate import RunResult
from substrate.topology.runtime import RunOptions

from .topology import FanoutReview, ReviewSubject

RECORDS = Path(__file__).parent / "records"
SUBJECT = ReviewSubject.of(
    compared_with="HEAD~1",
    content=(
        "diff --git a/app.py b/app.py\n"
        "--- a/app.py\n"
        "+++ b/app.py\n"
        "@@ -1,2 +1,2 @@\n"
        " def f(x):\n"
        "-    return x\n"
        "+    return x / 0"
    ),
)


async def ci_mode(record_root: Path, **options: Unpack[RunOptions]) -> RunResult:
    review = FanoutReview(
        SUBJECT, reviewers=stand_in_reviewers(), judge=stand_in_judge(), deterministic=True
    )
    return await review.run(record_root, **options)


RUNS = {"ci_mode": ci_mode}
