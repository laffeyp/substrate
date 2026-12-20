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
