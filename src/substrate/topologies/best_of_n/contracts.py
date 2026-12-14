# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The shared best-of-N + correction record contract — the loop's vocabulary, in its CANONICAL home.

Moved here from coding_flow (review #61): the shared/lower loop module must not import its records
from a specific/higher consumer — that is a layering inversion and becomes a circular import the
moment coding_flow migrates onto best_of_n (the #43 refactor). Now the dependency flows one way:
best_of_n owns the contract; coding_flow, the swebench Repairer, and code_evolution all import it
from here.

Registered in `process/WORKING_AGREEMENT.md` (#22). Frozen Structs; the bus boundary validates them.
"""

from __future__ import annotations

from msgspec import Struct


class Draft(Struct, frozen=True):
    round: int
    slot: int
    context: str


class Candidate(Struct, frozen=True):
    round: int
    slot: int
    response: str


class Verdict(Struct, frozen=True):
    round: int
    slot: int
    passed: bool
    returncode: int
    summary: str
    source: str = "gate"


class Solved(Struct, frozen=True):
    round: int
    slot: int


class Exhausted(Struct, frozen=True):
    rounds: int
