---
id: 297
status: pending
phase: 4
pass_kind: observation
---

# Sprint 297 — k-means is tested by its record

## scope

`tests/examples/k_means/test_topology.py` is created. It checks the rounds of a small clustering from its record, the end of a run that settles and of one that runs out of rounds, and what `KMeans` refuses.

## prerequisites

- 296 (creates `examples/k_means/topology.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `examples/k_means/topology.py`, as card 296 creates it
- `examples/k_means/lloyd.py`, as card 294 creates it

## signal contract

### Emits

- no tag of the vocabulary; the events are those of `KMeans`

### Consumes

- the files under `context_files`

### Invariants

- The test runs the real Topology and replaces nothing of the project.

## artifact contract

### Files created

- `tests/examples/k_means/test_topology.py`

### Files modified

- none

### Edits

**`tests/examples/k_means/test_topology.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the rounds a k-means clustering records, how it ends, and what it refuses."""

import math

import msgspec
import pytest

from examples.k_means import Assigned, CentersMoved, KMeans, Settled
from substrate import RunStatus, read_record

TWO_PAIRS = ((0.0,), (1.0,), (10.0,), (11.0,))


def _recorded(root, event_type):
    return [
        msgspec.convert(frame["payload"], event_type)
        for frame in read_record(root)
        if frame["kind"] == event_type.__name__
    ]


async def test_the_centers_move_until_a_round_leaves_them_where_they_are(tmp_path):
    result = await KMeans(TWO_PAIRS, cluster_count=2, rounds=10).run(tmp_path)

    assert result.status is RunStatus.FINALISED
    assert _recorded(tmp_path, CentersMoved) == [
        CentersMoved(round=1, centers=((0.0,), (22 / 3,))),
        CentersMoved(round=2, centers=((0.5,), (10.5,))),
    ]
    assert _recorded(tmp_path, Settled) == [Settled(round=3, centers=((0.5,), (10.5,)))]


async def test_each_round_records_the_cluster_of_every_point(tmp_path):
    await KMeans(TWO_PAIRS, cluster_count=2, rounds=10).run(tmp_path)

    clusters = [assigned.clusters for assigned in _recorded(tmp_path, Assigned)]
    assert clusters == [(0, 1, 1, 1), (0, 0, 1, 1), (0, 0, 1, 1)]


async def test_a_run_out_of_rounds_ends_before_it_settles(tmp_path):
    result = await KMeans(TWO_PAIRS, cluster_count=2, rounds=1).run(tmp_path)

    assert result.status is RunStatus.FINALISED
    assert [moved.round for moved in _recorded(tmp_path, CentersMoved)] == [1]
    assert _recorded(tmp_path, Settled) == []


@pytest.mark.parametrize(
    ("points", "cluster_count", "rounds", "message"),
    [
        (((0.0,), (1.0, 2.0)), 2, 10, "the same number of coordinates"),
        (((0.0,), (math.nan,)), 2, 10, "not a finite number"),
        ((), 1, 10, "0 different points cannot make 1 clusters"),
        (TWO_PAIRS, 2, 0, "at least one round, not 0"),
    ],
    ids=["uneven-points", "not-a-number", "no-points", "no-rounds"],
)
def test_a_clustering_that_cannot_be_made_is_refused(points, cluster_count, rounds, message):
    with pytest.raises(ValueError, match=message):
        KMeans(points, cluster_count, rounds)
```

### Content assertions

- `sh -c 'test "$(grep -cE "^(async )?def test_" tests/examples/k_means/test_topology.py)" -eq 4'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/examples/k_means/test_topology.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/examples/k_means/test_topology.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/k_means/test_topology.py` returns 0

## observation contract

### Input fixtures

- Four points on a line, 0, 1, 10 and 11, and two clusters.

### Expected runtime signals

- `CentersMoved` in rounds 1 and 2, and `Settled` in round 3 with the centers 0.5 and 10.5.
- With one round allowed, one `CentersMoved` and no `Settled`.

## rules

- 10: the test is named for the module it tests.
- 21: each test runs a clustering as a caller would and reads its record.

## done criteria

The four tests, seven cases in all, pass.

## notes

The rounds worked out by hand: the centers start at 0 and 1. The points 1, 10 and 11 are nearest to the second, whose mean is 22/3. Then 1 is nearer to 0 than to 22/3, so the means are 0.5 and 10.5, and no point changes after that.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One file, one concept.
