# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The CI configuration of the code_review pattern: deterministic reviewers and judge, no network.

`RECORD` is the committed record this configuration regenerates.
"""

from __future__ import annotations

from pathlib import Path

from substrate.agents.deterministic_responder import DeterministicResponder
from substrate.agents.patterns.code_review import DEFAULT_ROLES, code_review_topology
from substrate.kernel.topology import Topology

RECORD = Path(__file__).resolve().parent / "records" / "ci_mode.record"


def ci_configuration() -> Topology:
    return code_review_topology(
        "def f(x):\n    return x / 0\n",
        responders={r: DeterministicResponder(seed=i) for i, r in enumerate(DEFAULT_ROLES)},
        judge=DeterministicResponder(seed=99),
        quorum=3,
        slow_roles=frozenset({"correctness", "clarity"}),
        linger_seconds=0.5,
    )
