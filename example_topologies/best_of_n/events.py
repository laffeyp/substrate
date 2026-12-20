# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The best-of-N loop's event kinds: Draft, Candidate, Verdict, Solved and Exhausted."""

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
