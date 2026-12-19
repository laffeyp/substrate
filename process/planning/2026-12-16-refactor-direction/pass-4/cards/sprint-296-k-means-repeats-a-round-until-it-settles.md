---
id: 296
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 296 — k-means repeats a round until it settles

## scope

`examples/k_means/topology.py` is created. It holds `KMeans`, a Topology of two Producers that start each other: `assign` gives each point to its nearest center, and `move` moves the centers to the means of their points, until no center moves or the rounds it was given are used. The package's face names the class and its events.

## prerequisites

- 294 (creates the package and `lloyd.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "The examples"
- `process/planning/2026-12-16-refactor-direction/pass-4/CHUNKS.md`, "What holds in every group"
- `examples/k_means/lloyd.py` and `examples/k_means/__init__.py`, as card 294 creates them
- `src/substrate/termination/recipes.py`, `threshold_count` and `any_of`
- `tests/topology/test_run.py`, the pattern of a named Topology

## signal contract

### Emits

- no tag of the vocabulary; the example's own events are `Assigned`, `CentersMoved` and `Settled`

### Consumes

- the files under `context_files`

### Invariants

- A `Settled` is recorded only when a whole round moved no center.
- The record holds the points, so each Producer can be run again from its recorded input.

## artifact contract

### Files created

- `examples/k_means/topology.py`

### Files modified

- `examples/k_means/__init__.py`

### Edits

**`examples/k_means/topology.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""K-means clustering, where two Producers start each other until no center moves."""

from __future__ import annotations

import math
from collections.abc import AsyncIterator, Sequence
from itertools import chain

from msgspec import Struct

from substrate import Initial, Producer, Topology, Trigger, any_of, quiescence, threshold_count

from .lloyd import Point, first_centers, moved_centers, nearest_centers


class AssignInput(Struct, frozen=True):
    round: int
    points: tuple[Point, ...]
    centers: tuple[Point, ...]


class Assigned(Struct, frozen=True):
    round: int
    centers: tuple[Point, ...]
    clusters: tuple[int, ...]


class MoveInput(Struct, frozen=True):
    points: tuple[Point, ...]
    assigned: Assigned


class CentersMoved(Struct, frozen=True):
    round: int
    centers: tuple[Point, ...]


class Settled(Struct, frozen=True):
    round: int
    centers: tuple[Point, ...]


async def assign(given: AssignInput) -> AsyncIterator[Assigned]:
    yield Assigned(
        round=given.round,
        centers=given.centers,
        clusters=nearest_centers(given.points, given.centers),
    )


async def move(given: MoveInput) -> AsyncIterator[CentersMoved | Settled]:
    assigned = given.assigned
    centers = moved_centers(given.points, assigned.clusters, assigned.centers)
    if centers == assigned.centers:
        yield Settled(round=assigned.round, centers=centers)
    else:
        yield CentersMoved(round=assigned.round, centers=centers)


def _refuse_incomparable(points: Sequence[Point]) -> None:
    if len({len(point) for point in points}) > 1:
        raise ValueError("the points do not all have the same number of coordinates")
    if not all(map(math.isfinite, chain.from_iterable(points))):
        raise ValueError("a coordinate of a point is not a finite number")


class KMeans(Topology):
    def __init__(self, points: Sequence[Point], cluster_count: int, rounds: int) -> None:
        _refuse_incomparable(points)
        if rounds < 1:
            raise ValueError(f"there must be at least one round, not {rounds}")
        all_points = tuple(points)
        assigner = Producer(assign, (Assigned,), deterministic=True)
        mover = Producer(move, (CentersMoved, Settled), deterministic=True)
        move_centers = Trigger(
            on=Assigned,
            start=mover,
            input=lambda context: MoveInput(points=all_points, assigned=context.event),
        )
        assign_again = Trigger(
            on=CentersMoved,
            start=assigner,
            input=lambda context: AssignInput(
                round=context.event.round + 1, points=all_points, centers=context.event.centers
            ),
        )
        first_round = AssignInput(
            round=1, points=all_points, centers=first_centers(all_points, cluster_count)
        )
        super().__init__(
            producers=(assigner, mover),
            triggers=(move_centers, assign_again),
            initial=(Initial(assigner, first_round),),
            termination=any_of(threshold_count(CentersMoved.__name__, rounds), quiescence()),
        )
```

**`examples/k_means/__init__.py`**, the last three lines, as card 294 creates them. Old:

```python
from .lloyd import Point

__all__ = ["Point"]
```

New:

```python
from .lloyd import Point
from .topology import Assigned, CentersMoved, KMeans, Settled

__all__ = ["Assigned", "CentersMoved", "KMeans", "Point", "Settled"]
```

### Content assertions

- `uv run --locked --extra dev --python 3.12 python -c "from examples.k_means import KMeans; KMeans([(0.0,), (1.0,)], cluster_count=2, rounds=5).validate()"`
- `sh -c '! grep -nE "\bAny\b|dataclass" examples/k_means/topology.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check examples/k_means` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check examples/k_means` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001 examples/k_means/topology.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy examples/k_means` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py` returns 0

## observation contract

Card 297 observes the Topology: its rounds, its end and what it refuses.

## rules

- 11: the arithmetic stays in `lloyd.py`; this module holds the events, the bodies and their arrangement.
- 12: `threshold_count`, `any_of` and `quiescence` of substrate.
- 13: a loop of two Producers is the known form of an iteration on the Bus; no class stands for it.
- 14: each body is one step of a round; points that cannot be compared are refused first.
- 15: the class shows its own `__init__`, sets no attribute, and is ready to run once constructed.
- 16: every Producer's input is a frozen Struct.
- 18: the class is handed its points.

## done criteria

`KMeans(points, cluster_count=3, rounds=300)` is a valid Topology, and the package names the class and its events.

## notes

`move` decides whether the centers have settled, because it has both the old and the new ones. Its answer is the type of its event, so no Trigger needs a Predicate: `CentersMoved` starts the next round, and after `Settled` nothing is left to do and the run ends by `quiescence`.

The centers are compared with `==`. When no point changes its cluster the means are worked out from the same numbers and come out the same. `rounds` bounds the run in every case, as `max_iter` does in scikit-learn's `KMeans`; a run that uses them all ends on a `CentersMoved` and records no `Settled`.

`Assigned` carries the centers its clusters refer to, because a cluster is the number of a center and says nothing without them.

The points are in the input of every Producer, and so in the record once for each step. That is the price of a record from which each step can be run again.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation is in the next card.
- [x] Two files, one concept.
