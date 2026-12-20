# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The code review of a fixed function by stand-ins for its models, and the place of its record."""

from __future__ import annotations

from pathlib import Path
from typing import Unpack

from substrate import RunResult, Topology
from substrate.topology.runtime import RunOptions
from substrate_language_models.deterministic_responder import DeterministicResponder
from substrate_language_models.model_call import Responder

from .topology import DEFAULT_ROLES, code_review_topology

RECORDS = Path(__file__).parent / "records"
CODE = "def f(x):\n    return x / 0\n"


def stand_in_reviewers() -> dict[str, Responder]:
    return {role: DeterministicResponder(seed=seed) for seed, role in enumerate(DEFAULT_ROLES)}


def stand_in_judge() -> Responder:
    return DeterministicResponder(seed=99)


def ci_mode_topology() -> Topology:
    return code_review_topology(
        CODE,
        responders=stand_in_reviewers(),
        judge=stand_in_judge(),
        quorum=3,
        slow_roles=frozenset({"correctness", "clarity"}),
        linger_seconds=0.5,
    )


async def ci_mode(record_root: Path, **options: Unpack[RunOptions]) -> RunResult:
    return await ci_mode_topology().run(record_root, **options)


RUNS = {"ci_mode": ci_mode}
