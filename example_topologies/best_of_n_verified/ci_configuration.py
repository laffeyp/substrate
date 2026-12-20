# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Best-of-N verified with a stand-in drafter and a check, and the folder of its record."""

from __future__ import annotations

from pathlib import Path
from typing import Unpack

from example_topologies.prompts import prompt_environment
from substrate import RunResult
from substrate_language_models.deterministic_responder import DeterministicResponder
from substrate_language_models.model_call import Responder
from substrate.topology.runtime import RunOptions

from .topology import BestOfNVerified
from .verification import verify_by_check

RECORDS = Path(__file__).parent / "records"
TASK = "double 3 to produce 6"


def stand_in_drafter() -> Responder:
    return DeterministicResponder(seed=11)


def has_answer_six(response: str) -> tuple[bool, str]:
    if "6" in response:
        return True, "found 6"
    return False, "did not find 6"


async def ci_mode(record_root: Path, **options: Unpack[RunOptions]) -> RunResult:
    best = BestOfNVerified(
        TASK,
        drafter=stand_in_drafter(),
        verify=verify_by_check(has_answer_six),
        prompts=prompt_environment("example_topologies.best_of_n_verified"),
        n=2,
        max_rounds=1,
        deterministic=True,
    )
    return await best.run(record_root, **options)


RUNS = {"ci_mode": ci_mode}
