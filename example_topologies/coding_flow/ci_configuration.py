# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The models of the coding flow, stand-ins or live ones, and the place of its record."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Unpack

from example_topologies.responders import model_responder
from substrate import RunResult
from substrate.topology.runtime import RunOptions
from substrate_language_models.deterministic_responder import DeterministicResponder
from substrate_language_models.model_call import Responder

from .task import CodingTask, kvstore_task
from .topology import CodingFlow

RECORDS = Path(__file__).parent / "records"
TASK = kvstore_task()


def ci_responders(task: CodingTask, n: int = 3) -> list[Responder]:
    return [
        DeterministicResponder(seed=slot, menu=[task.ci_good if slot == n - 1 else task.ci_bad])
        for slot in range(n)
    ]


def walkthrough_responders(
    models: list[str] | str, *, temperature: float = 0.6, max_tokens: int = 4096
) -> list[Responder]:
    names = [models] if isinstance(models, str) else models
    return [model_responder(name, temperature=temperature, max_tokens=max_tokens) for name in names]


def ci_mode_topology() -> CodingFlow:
    return CodingFlow(
        TASK,
        responders=ci_responders(TASK, n=1),
        n=1,
        environment={**os.environ, "COLUMNS": "80"},
        deterministic=True,
    )


async def ci_mode(record_root: Path, **options: Unpack[RunOptions]) -> RunResult:
    return await ci_mode_topology().run(record_root, **options)


RUNS = {"ci_mode": ci_mode}
