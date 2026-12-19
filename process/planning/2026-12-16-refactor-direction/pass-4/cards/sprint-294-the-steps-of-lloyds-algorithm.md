---
id: 294
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 294 — the steps of Lloyd's algorithm are one module

## scope

The package `examples/k_means/` is created with `lloyd.py`, which holds the arithmetic of k-means: the centers it starts from, the nearest center of each point, and the centers moved to the mean of their points. The package's face names the type `Point`.

## prerequisites

- 006 (creates `examples/`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/PLAN-2026-12-16-refactor-direction-r4.md`, pass 4
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "The examples"

## signal contract

### Emits

- none; the module runs nothing

### Consumes

- the files under `context_files`

### Invariants

- The same points and centers give the same result in every run: nothing is drawn at random.

## artifact contract

### Files created

- `examples/k_means/__init__.py`
- `examples/k_means/lloyd.py`

### Files modified

- none

### Edits

**`examples/k_means/__init__.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""K-means clustering as a Topology."""

from .lloyd import Point

__all__ = ["Point"]
```

**`examples/k_means/lloyd.py`**, the whole new file:

```python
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
```

### Content assertions

- `uv run --locked --extra dev --python 3.12 python -c "from examples.k_means.lloyd import first_centers, moved_centers, nearest_centers"`
- `sh -c '! grep -nE "random|numpy" examples/k_means/lloyd.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check examples/k_means` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check examples/k_means` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001 examples/k_means/lloyd.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy examples/k_means` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py` returns 0

## observation contract

Card 295 observes the module: the centers it starts from, chooses and moves.

## rules

- 11: the arithmetic is known to this module alone; the Topology knows how a round follows another.
- 12: `math.dist`, `statistics.fmean`, `defaultdict` and `dict.fromkeys` of the standard library; no new dependency.
- 14: each function is one step of the algorithm and bears its name.
- 18: every function takes values and returns values.

## done criteria

The three steps exist as three functions of values.

## notes

The form lets a `topology.py` that holds more than one decision be cut into modules the deck names. `DECK-no-model.md` names this one, for S. P. Lloyd, "Least Squares Quantization in PCM" (1982).

The choices the algorithm leaves open, each as it is known:

- The first centers are the first points of the data, as in MacQueen, "Some Methods for Classification and Analysis of Multivariate Observations" (1967). Equal points are taken once, because two centers at one place leave one of them without points.
- A point as near to two centers goes to the first of them.
- A center that no point is nearest to stays where it is, as in Spark's `KMeans.scala`, where only the centers that received points are written anew.

`fmean` adds without rounding on the way, so the mean does not depend on the order of the points.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation is in the next card.
- [x] Two files, one concept.
