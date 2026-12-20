# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The adversarial pair with stand-ins for its two models, and the place of its record."""

from __future__ import annotations

from pathlib import Path
from typing import Unpack

from example_topologies.prompts import prompt_environment
from substrate import RunResult
from substrate_language_models.deterministic_responder import DeterministicResponder
from substrate.topology.runtime import RunOptions

from .topology import AdversarialPair

RECORDS = Path(__file__).parent / "records"

WRITER = DeterministicResponder(seed=1)
FINDER = DeterministicResponder(seed=2)


def ci_mode_topology() -> AdversarialPair:
    return AdversarialPair(
        writer=WRITER,
        finder=FINDER,
        prompts=prompt_environment("example_topologies.adversarial_pair"),
        deterministic=True,
    )


async def ci_mode(record_root: Path, **options: Unpack[RunOptions]) -> RunResult:
    return await ci_mode_topology().run(record_root, **options)


RUNS = {"ci_mode": ci_mode}
