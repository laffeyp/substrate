# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the steps of Lloyd's algorithm: where centers start, which is nearest, where they move."""

import pytest

from example_topologies.k_means.lloyd import first_centers, moved_centers, nearest_centers


def test_the_first_different_points_are_the_first_centers():
    points = ((1.0, 1.0), (1.0, 1.0), (2.0, 2.0), (3.0, 3.0))

    assert first_centers(points, 2) == ((1.0, 1.0), (2.0, 2.0))


@pytest.mark.parametrize("count", [0, 3])
def test_a_number_of_clusters_the_points_cannot_make_is_refused(count):
    with pytest.raises(ValueError, match=f"2 different points cannot make {count} clusters"):
        first_centers(((1.0,), (1.0,), (2.0,)), count)


def test_each_point_belongs_to_the_nearest_center():
    points = ((0.0, 0.0), (9.0, 9.0), (1.0, 0.0))

    assert nearest_centers(points, ((0.0, 1.0), (10.0, 10.0))) == (0, 1, 0)


def test_a_point_between_two_centers_belongs_to_the_first():
    assert nearest_centers(((5.0,),), ((0.0,), (10.0,))) == (0,)


def test_a_center_moves_to_the_mean_of_its_points():
    points = ((0.0, 0.0), (2.0, 4.0), (9.0, 9.0))

    assert moved_centers(points, (0, 0, 1), ((0.0, 0.0), (8.0, 8.0))) == ((1.0, 2.0), (9.0, 9.0))


def test_a_center_without_points_stays_where_it_is():
    assert moved_centers(((0.0,), (2.0,)), (0, 0), ((0.0,), (9.0,))) == ((1.0,), (9.0,))
