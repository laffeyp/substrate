# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The fan-out review with stand-in Responders and a fixed change, and its record's folder."""

from __future__ import annotations

from pathlib import Path
from typing import Unpack

from substrate import RunResult
from substrate_language_models.deterministic_responder import DeterministicResponder
from substrate_language_models.model_call import Responder
from substrate.topologies.code_review import DEFAULT_ROLES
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


def stand_in_reviewers() -> dict[str, Responder]:
    return {role: DeterministicResponder(seed=seed) for seed, role in enumerate(DEFAULT_ROLES)}


def stand_in_judge() -> Responder:
    return DeterministicResponder(seed=99)


async def ci_mode(record_root: Path, **options: Unpack[RunOptions]) -> RunResult:
    review = FanoutReview(
        SUBJECT, reviewers=stand_in_reviewers(), judge=stand_in_judge(), deterministic=True
    )
    return await review.run(record_root, **options)


RUNS = {"ci_mode": ci_mode}
