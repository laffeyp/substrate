---
id: 295
status: pending
phase: 4
pass_kind: observation
---

# Sprint 295 — the steps of Lloyd's algorithm are tested

## scope

`tests/examples/k_means/test_lloyd.py` is created. It checks the first centers, the nearest center of a point, the center moved to the mean of its points, and a center that has none.

## prerequisites

- 294 (creates `examples/k_means/lloyd.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `examples/k_means/lloyd.py`, as card 294 creates it

## signal contract

### Emits

- none; no Topology runs

### Consumes

- the files under `context_files`

### Invariants

- The test calls only the public functions of the module.

## artifact contract

### Files created

- `tests/examples/k_means/test_lloyd.py`

### Files modified

- none

### Edits

**`tests/examples/k_means/test_lloyd.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the steps of Lloyd's algorithm: where centers start, which is nearest, where they move."""

import pytest

from examples.k_means.lloyd import first_centers, moved_centers, nearest_centers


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
```

### Content assertions

- `sh -c 'test "$(grep -c "^def test_" tests/examples/k_means/test_lloyd.py)" -eq 6'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/examples/k_means/test_lloyd.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/examples/k_means/test_lloyd.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/k_means/test_lloyd.py` returns 0

## observation contract

### Input fixtures

- Points and centers of one and two coordinates, typed in each test.

### Expected output

- The centers and clusters the tests name.

## rules

- 10: the test is named for the module it tests.
- 21: each test checks one step by what a caller gets back.

## done criteria

The six tests, seven cases in all, pass.

## notes

Every expected mean is a number that a float holds exactly, so the tests compare with `==`.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One file, one concept.
