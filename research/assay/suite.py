# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Suite / Case / Arm — what an assay run executes (Sprint 4 inputs).

A Suite is the PRE-REGISTERED benchmark: a frozen Case set, the Arm matrix (the control comparison),
the Oracle that grades every Case, the control Arm the paired comparison is measured against, and
the single pre-registered primary endpoint + the published null-acceptance rule. Pre-registration is
the anti-cherry-pick discipline (design §4.2/4.3): the Cases and the headline are fixed before any
run, so neither the task set nor the metric can be chosen after seeing results.
"""

from __future__ import annotations

import re
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from msgspec import Struct

from substrate import Topology as Topology
from research.assay.oracle import Oracle

_SAFE_TOKEN = re.compile(r"^[A-Za-z0-9._+-]+$")


def _check_token(value: str, what: str) -> None:
    if not _SAFE_TOKEN.match(value) or "__" in value:
        raise ValueError(
            f"{what} must match [A-Za-z0-9._+-]+ and contain no '__' "
            f"(it becomes a '__'-joined run-root path segment); got {value!r}"
        )


FULL = "full"
ABLATION = "ablation"
BASELINE = "baseline"
PLACEBO = "placebo"
_ROLES = frozenset({FULL, ABLATION, BASELINE, PLACEBO})


class Case(Struct, frozen=True):
    case_id: str
    payload: dict[str, Any]
    ground_truth: Any


@dataclass(frozen=True)
class Arm:
    name: str
    build: Callable[[Case], Topology]
    role: str = FULL

    def __post_init__(self) -> None:
        if self.role not in _ROLES:
            raise ValueError(f"Arm role must be one of {sorted(_ROLES)}; got {self.role!r}")
        _check_token(self.name, "Arm.name")


@dataclass(frozen=True)
class Suite:
    name: str
    version: str
    cases: tuple[Case, ...]
    arms: tuple[Arm, ...]
    oracle: Oracle
    primary_metric: str
    null_rule: str
    control_arm: str | None = None
    equivalence_margin: float = 0.1
    pass_k: int = 1

    def __post_init__(self) -> None:
        if not self.cases:
            raise ValueError("a Suite needs at least one Case")
        if not self.arms:
            raise ValueError("a Suite needs at least one Arm")
        names = [a.name for a in self.arms]
        if len(set(names)) != len(names):
            raise ValueError(f"Arm names must be unique; got {names}")
        if self.control_arm is not None and self.control_arm not in names:
            raise ValueError(f"control_arm {self.control_arm!r} is not among arms {names}")
        for case in self.cases:
            _check_token(case.case_id, "Case.case_id")
        if self.equivalence_margin <= 0:
            raise ValueError("equivalence_margin must be > 0 (the TOST margin)")
        if self.pass_k < 1:
            raise ValueError("pass_k must be >= 1")
