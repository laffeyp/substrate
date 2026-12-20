# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Which programs are the parents of the next generation, and when the search is over."""

from __future__ import annotations

from collections.abc import Sequence

from msgspec import Struct


class Program(Struct, frozen=True):
    gen: int
    slot: int
    code: str
    cost: int


class Selection:
    def __init__(self, *, max_generations: int = 4, elite_size: int = 2, patience: int = 3) -> None:
        _refuse_below(1, "max_generations", max_generations)
        _refuse_below(0, "elite_size", elite_size)
        _refuse_below(1, "patience", patience)
        self._max_generations = max_generations
        self._elite_size = elite_size
        self._patience = patience

    def elite(self, programs: Sequence[Program]) -> tuple[Program, ...]:
        return tuple(sorted(programs, key=_rank)[: self._elite_size])

    def is_over(self, programs: Sequence[Program], gen: int) -> bool:
        return gen >= self._max_generations or self._is_stagnant(programs, gen)

    def _is_stagnant(self, programs: Sequence[Program], gen: int) -> bool:
        earlier = [program.cost for program in programs if program.gen <= gen - self._patience]
        return bool(earlier) and min(earlier) == min(program.cost for program in programs)


def best(programs: Sequence[Program]) -> Program | None:
    return min(programs, key=_rank, default=None)


def _refuse_below(least: int, name: str, number: int) -> None:
    if number < least:
        raise ValueError(f"{name} must be >= {least}, got {number}")


def _rank(program: Program) -> tuple[int, int, int]:
    return program.cost, program.gen, program.slot
