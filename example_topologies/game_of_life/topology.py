# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Conway's Game of Life, where each cell of a generation is computed by its own Producer."""

from __future__ import annotations

from collections.abc import AsyncIterator, Iterable
from itertools import groupby
from operator import attrgetter

import msgspec
from msgspec import Struct

from substrate import (
    Ctx,
    Event,
    Initial,
    Predicate,
    Producer,
    Topology,
    Trigger,
    View,
    ViewName,
    any_of,
    kind_buffer,
    kind_count,
    quiescence,
    threshold_count,
)

from .grid import BLINKER, Grid, is_rectangular, next_state, patch_around


class Generation(Struct, frozen=True):
    tick: int
    grid: Grid


class CellTick(Struct, frozen=True):
    tick: int
    row: int
    col: int


class Neighborhood(Struct, frozen=True):
    tick: int
    row: int
    col: int
    patch: Grid


class CellNext(Struct, frozen=True):
    tick: int
    row: int
    col: int
    alive: int


async def world(generation: Generation) -> AsyncIterator[Generation | CellTick]:
    yield generation
    for row, states in enumerate(generation.grid):
        for col in range(len(states)):
            yield CellTick(tick=generation.tick, row=row, col=col)


async def cell(around: Neighborhood) -> AsyncIterator[CellNext]:
    yield CellNext(tick=around.tick, row=around.row, col=around.col, alive=next_state(around.patch))


def _grid_in(_previous: Grid, event: Event) -> Grid:
    return msgspec.convert(event.payload, Generation).grid


def _grid_of(cells: Iterable[CellNext]) -> Grid:
    in_order = sorted(cells, key=attrgetter("row", "col"))
    return tuple(
        tuple(computed.alive for computed in row)
        for _, row in groupby(in_order, key=attrgetter("row"))
    )


class GameOfLife(Topology):
    def __init__(
        self, first: Grid = BLINKER, generations: int = 2, *, deterministic: bool = True
    ) -> None:
        if not is_rectangular(first):
            raise ValueError("the first grid must be rectangular and hold at least one cell")
        if generations < 0:
            raise ValueError(f"the number of generations cannot be negative: {generations}")
        cell_count = len(first) * len(first[0])
        the_world = Producer(world, (Generation, CellTick), deterministic=deterministic)
        one_cell = Producer(cell, (CellNext,), deterministic=deterministic)
        grid = View(ViewName("grid"), tuple, tuple, on=Generation, fold=_grid_in)
        computed = kind_buffer(CellNext)
        computed_count = kind_count(CellNext)
        is_generation_complete: Predicate[Ctx[CellNext]] = Predicate(
            lambda context: context[computed_count] % cell_count == 0
        )
        compute_cell = Trigger(
            on=CellTick,
            start=one_cell,
            input=lambda context: Neighborhood(
                tick=context.event.tick,
                row=context.event.row,
                col=context.event.col,
                patch=patch_around(context[grid], context.event.row, context.event.col),
            ),
        )
        step = Trigger(
            on=CellNext,
            start=the_world,
            when=is_generation_complete,
            input=lambda context: Generation(
                tick=context.event.tick + 1, grid=_grid_of(context[computed][-cell_count:])
            ),
        )
        super().__init__(
            producers=(the_world, one_cell),
            views=(grid, computed, computed_count),
            triggers=(compute_cell, step),
            initial=(Initial(the_world, Generation(tick=0, grid=first)),),
            termination=any_of(threshold_count(Generation.__name__, generations + 1), quiescence()),
        )
