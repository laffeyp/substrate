# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Code evolution with a stand-in for its model, and the place of its record."""

from __future__ import annotations

from pathlib import Path
from typing import Unpack

from example_topologies.prompts import prompt_environment
from substrate import RunResult
from substrate_language_models.deterministic_responder import DeterministicResponder
from substrate.topologies.coding_flow.task import kvstore_task
from substrate.topology.runtime import RunOptions

from .selection import Selection
from .topology import CodeEvolution

RECORDS = Path(__file__).parent / "records"

TASK = kvstore_task()
MUTATOR = DeterministicResponder(menu=[TASK.ci_good])


async def ci_mode(record_root: Path, **options: Unpack[RunOptions]) -> RunResult:
    evolution = CodeEvolution(
        TASK,
        responders=[MUTATOR],
        prompts=prompt_environment("example_topologies.code_evolution"),
        selection=Selection(max_generations=2),
        candidates=1,
        deterministic=True,
    )
    return await evolution.run(record_root, **options)


RUNS = {"ci_mode": ci_mode}
