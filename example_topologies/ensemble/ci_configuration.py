# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The ensemble with stand-in Responders, and the folder of its record."""

from __future__ import annotations

from pathlib import Path
from typing import Unpack

from example_topologies.prompts import prompt_environment
from substrate import RunResult
from substrate_language_models.deterministic_responder import DeterministicResponder
from substrate_language_models.model_call import Responder
from substrate.topology.runtime import RunOptions

from .topology import Ensemble

RECORDS = Path(__file__).parent / "records"
QUESTION = "Capital of France?"


def stand_in_members() -> dict[str, Responder]:
    return {
        f"m{seed}": DeterministicResponder(seed=seed, menu=["Paris", "Lyon", "Nice"])
        for seed in range(5)
    }


def stand_in_adjudicator() -> Responder:
    return DeterministicResponder(seed=99, menu=["m0", "m1", "m2"])


async def ci_mode(record_root: Path, **options: Unpack[RunOptions]) -> RunResult:
    ensemble = Ensemble(
        QUESTION,
        members=stand_in_members(),
        adjudicator=stand_in_adjudicator(),
        prompts=prompt_environment("example_topologies.ensemble"),
        deterministic=True,
    )
    return await ensemble.run(record_root, **options)


RUNS = {"ci_mode": ci_mode}
