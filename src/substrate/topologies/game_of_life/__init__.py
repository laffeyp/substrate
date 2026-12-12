# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Conway's Game of Life — a tick-based simulation (Wave 15).

The canonical cellular automaton as a Substrate topology, and the shape the "simulation"
slot is about: many Producers acting each tick against a shared world-state Producer, the
whole run replayable from the log.

  - a `world` Producer emits the current `Generation` (the shared grid) and fans it out as
    one `CellTick` per cell;
  - a `cell` Producer per cell reads its 3x3 neighborhood from the shared grid, applies the
    Life rule (a live cell with 2-3 live neighbors survives; a dead cell with exactly 3 is
    born), and emits its next state;
  - when every cell of a generation has reported, a step Trigger assembles the next grid and
    re-fires `world` for the next tick.

Every cell of a generation runs CONCURRENTLY — the substrate's "nothing sequential that
doesn't have to be" — and the run is replayable from the log: the grid at every generation is
on the record, and the run re-derives identically (the Life rule is a pure function). The loop
is bounded by a generation budget; the grid at each step is a typed event, not hidden state.

CI: a 5x5 grid seeded with a blinker — a period-2 oscillator that flips vertical -> horizontal
-> vertical — run for two generations, so the committed record returns to its start. A
convergence early-stop (still life / repeated grid) is a natural extension; the budget keeps
the demo crisp.

Stage 5 of the substrate refactor: `game_of_life_topology` returns a frozen typed `Topology`
declaration (design review r3 "Topology construction"), not a builder-function callback.
The two Producer kinds derive from their body functions (`world`, `cell`); the
two Trigger ids fall out of the code (`cell-on-cell-tick`, `world-on-cell-next`); the two View
names pin to the closed `_Vocab` enum (`gens` / `nexts` — a contract the Triggers read). The events
are byte-identical to the pre-conversion builder's under a committed derived-name map (only the
derived names and `fingerprint.qualname` differ). The records-only `game_of_life_glider` variant
(`bundled.py`: same engine, a 7x7 glider for four generations) is regenerated under its own name map.
"""

from __future__ import annotations

from collections.abc import AsyncIterator
from enum import StrEnum
from typing import Any

from msgspec import Struct

from substrate.kernel.trigger import PerEvent
from substrate.termination import any_of, threshold_count
from substrate.kernel.termination import quiescence
from substrate.views import KindBuffer
from ...kernel.producer import Body, Producer
from ...kernel.topology import Initial, Topology
from ...kernel.trigger import Trigger
from ...kernel.view import View
from ...kernel.names import ViewName


class Generation(Struct, frozen=True):
    tick: int
    grid: list[list[int]]


class CellTick(Struct, frozen=True):
    tick: int
    row: int
    col: int


class CellNext(Struct, frozen=True):
    tick: int
    row: int
    col: int
    alive: int


def blinker(rows: int = 5, cols: int = 5) -> list[list[int]]:
    """A centered vertical blinker — the simplest oscillator (period 2)."""
    grid = [[0] * cols for _ in range(rows)]
    r, c = rows // 2, cols // 2
    grid[r - 1][c] = grid[r][c] = grid[r + 1][c] = 1
    return grid


def glider(rows: int = 7, cols: int = 7) -> list[list[int]]:
    """The iconic glider — a spaceship that is ASYMMETRIC (no mirror symmetry) and MOVING (it
    translates one cell diagonally per period-4). The asymmetry is the point: it gives a frame that a
    pure L-R / U-D mirror render bug would diverge on, which a mirror-symmetric blinker cannot (the
    pixel-decode harness's mirror-blind spot). Offset one cell from the top-left so it
    has a full neighborhood and room to travel without hitting an edge for a few generations."""
    grid = [[0] * cols for _ in range(rows)]
    for r, c in [(1, 2), (2, 3), (3, 1), (3, 2), (3, 3)]:
        grid[r][c] = 1
    return grid


def _patch(grid: list[list[int]], r: int, c: int) -> list[list[int]]:
    """The 3x3 neighborhood around (r, c); off-grid cells are dead (finite, non-wrapping)."""
    rows, cols = len(grid), len(grid[0])
    return [
        [
            grid[r + dr][c + dc] if 0 <= r + dr < rows and 0 <= c + dc < cols else 0
            for dc in (-1, 0, 1)
        ]
        for dr in (-1, 0, 1)
    ]


def _life(patch: list[list[int]]) -> int:
    """The Life rule applied to a 3x3 patch (self at the center)."""
    alive = patch[1][1]
    neighbors = sum(sum(row) for row in patch) - alive
    return 1 if (alive and neighbors in (2, 3)) or (not alive and neighbors == 3) else 0


def _assemble(nexts: list[dict[str, Any]], tick: int, rows: int, cols: int) -> list[list[int]]:
    """Build the next grid from the CellNext events of `tick`."""
    grid = [[0] * cols for _ in range(rows)]
    for e in nexts:
        if e["tick"] == tick:
            grid[e["row"]][e["col"]] = e["alive"]
    return grid


class _Vocab(StrEnum):
    """The two View names the Triggers read — a contract across the engine (the step predicate
    counts `nexts`; the compute-cell input reads the latest grid from `gens`), so they pin to a
    closed enum rather than derive. The Producer kinds (`world`, `cell`) and the Trigger ids
    (`cell-on-cell-tick`, `world-on-cell-next`) are not here; they fall out of the code."""

    GENS = "gens"
    NEXTS = "nexts"


# The shared world-state (latest Generation grid) every cell reads, and the cells' reports for the
# current generation the step Trigger counts. Decoded as the raw payload dicts (identity) — the
# predicate and input index them as dicts (`["grid"]`, `["tick"]`), as the builder form did — so the
# View does not convert them to Structs. The names pin to `_Vocab` (enum, not author literals).
_GENS: View[tuple[dict[str, Any], ...]] = View(
    ViewName(_Vocab.GENS.value), lambda: KindBuffer("Generation"), lambda raw: tuple(raw)
)
_NEXTS: View[tuple[dict[str, Any], ...]] = View(
    ViewName(_Vocab.NEXTS.value), lambda: KindBuffer("CellNext"), lambda raw: tuple(raw)
)


def _world_factory(generations: int) -> Body[Any, Any]:
    """The `world` body (closes over `generations`). Its name gives the derived Producer kind
    `world` and the `fingerprint.qualname` `_world_factory.<locals>.world`."""

    async def world(inp: Any) -> AsyncIterator[Any]:
        tick = int(inp.get("tick", 0)) if hasattr(inp, "get") else 0
        grid = list(inp.get("grid", [])) if hasattr(inp, "get") else []
        # the shared world-state for this generation.
        yield Generation(tick=tick, grid=grid)
        # fan out one work item per cell, while there is budget left to advance.
        if tick < generations:
            for r in range(len(grid)):
                for c in range(len(grid[0])):
                    yield CellTick(tick=tick, row=r, col=c)

    return world


def _cell_factory() -> Body[Any, Any]:
    """The `cell` body. Its name gives the derived Producer kind `cell` and the
    `fingerprint.qualname` `_cell_factory.<locals>.cell`."""

    async def cell(inp: Any) -> AsyncIterator[Any]:
        # the cell decides its own next state from its local view of the shared world.
        patch = list(inp.get("patch", [[0, 0, 0]] * 3)) if hasattr(inp, "get") else [[0, 0, 0]] * 3
        yield CellNext(
            tick=int(inp.get("tick", 0)),
            row=int(inp.get("row", 0)),
            col=int(inp.get("col", 0)),
            alive=_life(patch),
        )

    return cell


def game_of_life_topology(
    *,
    initial: list[list[int]] | None = None,
    generations: int = 2,
    deterministic: bool = True,
) -> Topology:
    """Build the Game of Life topology as a frozen declaration. The `world` Producer emits each
    Generation and fans it out as one CellTick per cell; a `cell` Producer per cell applies the Life
    rule against the shared grid; when all cells of a generation report, the next grid is assembled
    and the tick advances, for `generations` steps. `initial` defaults to a 5x5 blinker."""

    grid0 = initial if initial is not None else blinker()
    if not grid0 or not grid0[0] or any(len(r) != len(grid0[0]) for r in grid0):
        raise ValueError("game_of_life: initial must be a non-empty RECTANGULAR 2-D grid")
    rows, cols = len(grid0), len(grid0[0])
    cell_count = rows * cols

    world = Producer(
        _world_factory(generations), (Generation, CellTick), deterministic=deterministic
    )
    cell = Producer(_cell_factory(), (CellNext,), deterministic=deterministic)

    # each cell reads its neighborhood from the shared grid and computes its next state. The id
    # derives as `cell-on-cell-tick` (what it starts, on the event).
    compute_cell: Trigger[CellTick, Any] = Trigger(
        on=CellTick,
        start=cell,
        input=lambda c: {
            "tick": c.event.tick,
            "row": c.event.row,
            "col": c.event.col,
            "patch": _patch(c[_GENS][-1]["grid"], c.event.row, c.event.col),
        },
        policy=PerEvent(),
    )
    # when every cell of this generation has reported, assemble the next grid and advance the tick —
    # the predicate is true exactly once per generation, when the last cell lands. The id derives as
    # `world-on-cell-next`.
    step: Trigger[CellNext, Any] = Trigger(
        on=CellNext,
        start=world,
        when=lambda c: sum(1 for e in c[_NEXTS] if e["tick"] == c.event.tick) == cell_count,
        input=lambda c: {
            "tick": c.event.tick + 1,
            "grid": _assemble(list(c[_NEXTS]), c.event.tick, rows, cols),
        },
        policy=PerEvent(),
    )
    # the run ends when the final generation's grid lands (generations + 1 grids total).
    return Topology(
        producers=(world, cell),
        views=(_GENS, _NEXTS),
        triggers=(compute_cell, step),
        initial=(Initial(world, {"tick": 0, "grid": grid0}),),
        termination=any_of(
            threshold_count("Generation", generations + 1),
            quiescence(),
        ),
    )
