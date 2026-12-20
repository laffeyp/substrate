# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the rounds a k-means clustering records, how it ends, and what it refuses."""

import math

import pytest

from example_topologies.k_means import Assigned, CentersMoved, KMeans, Settled
from substrate import RunStatus
from example_topologies.recorded_events import recorded

TWO_PAIRS = ((0.0,), (1.0,), (10.0,), (11.0,))


async def test_the_centers_move_until_a_round_leaves_them_where_they_are(tmp_path):
    result = await KMeans(TWO_PAIRS, cluster_count=2, rounds=10).run(tmp_path)

    assert result.status is RunStatus.FINALISED
    assert recorded(tmp_path, CentersMoved) == [
        CentersMoved(round=1, centers=((0.0,), (22 / 3,))),
        CentersMoved(round=2, centers=((0.5,), (10.5,))),
    ]
    assert recorded(tmp_path, Settled) == [Settled(round=3, centers=((0.5,), (10.5,)))]


async def test_each_round_records_the_cluster_of_every_point(tmp_path):
    await KMeans(TWO_PAIRS, cluster_count=2, rounds=10).run(tmp_path)

    clusters = [assigned.clusters for assigned in recorded(tmp_path, Assigned)]
    assert clusters == [(0, 1, 1, 1), (0, 0, 1, 1), (0, 0, 1, 1)]


async def test_a_run_out_of_rounds_ends_before_it_settles(tmp_path):
    result = await KMeans(TWO_PAIRS, cluster_count=2, rounds=1).run(tmp_path)

    assert result.status is RunStatus.FINALISED
    assert [moved.round for moved in recorded(tmp_path, CentersMoved)] == [1]
    assert recorded(tmp_path, Settled) == []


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
