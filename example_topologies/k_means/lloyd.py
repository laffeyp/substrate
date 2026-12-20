# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Lloyd's algorithm for k-means: the first centers, the nearest center, and the moved centers."""

from __future__ import annotations

import math
from collections import defaultdict
from collections.abc import Sequence
from statistics import fmean

type Point = tuple[float, ...]


def first_centers(points: Sequence[Point], count: int) -> tuple[Point, ...]:
    different = tuple(dict.fromkeys(points))
    if not 1 <= count <= len(different):
        raise ValueError(f"{len(different)} different points cannot make {count} clusters")
    return different[:count]


def nearest_centers(points: Sequence[Point], centers: Sequence[Point]) -> tuple[int, ...]:
    return tuple(_nearest_center(point, centers) for point in points)


def moved_centers(
    points: Sequence[Point], clusters: Sequence[int], centers: Sequence[Point]
) -> tuple[Point, ...]:
    members: defaultdict[int, list[Point]] = defaultdict(list)
    for point, cluster in zip(points, clusters, strict=True):
        members[cluster].append(point)
    return tuple(
        _mean(members[cluster]) if cluster in members else center
        for cluster, center in enumerate(centers)
    )


def _nearest_center(point: Point, centers: Sequence[Point]) -> int:
    return min(range(len(centers)), key=lambda cluster: math.dist(point, centers[cluster]))


def _mean(points: Sequence[Point]) -> Point:
    return tuple(fmean(coordinates) for coordinates in zip(*points, strict=True))
