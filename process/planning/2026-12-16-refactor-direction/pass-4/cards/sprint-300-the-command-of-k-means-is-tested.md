---
id: 300
status: pending
phase: 4
pass_kind: observation
---

# Sprint 300 — the command of k-means is tested

## scope

`tests/examples/k_means/test_command_line.py` is created. It checks that the command clusters the points of the file it is given with the numbers its flags name, that it clusters the example's own points without one, and that a file it cannot use is a usage error.

## prerequisites

- 101 (creates `tests/support/recorded_events.py`)
- 299 (creates `examples/k_means/command_line.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `examples/k_means/command_line.py`, as card 299 creates it
- `examples/k_means/ci_configuration.py`, as card 298 creates it
- `tests/support/recorded_events.py`, as card 101 creates it

## signal contract

### Emits

- no tag of the vocabulary; the events are those of `KMeans`

### Consumes

- the files under `context_files`

### Invariants

- The test writes into `tmp_path` and nowhere else.

## artifact contract

### Files created

- `tests/examples/k_means/test_command_line.py`

### Files modified

- none

### Edits

**`tests/examples/k_means/test_command_line.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that the command of k-means clusters the points of the file it is given."""

import pytest

from examples.k_means import Assigned, CentersMoved, Settled
from examples.k_means.ci_configuration import POINTS
from examples.k_means.command_line import main
from tests.support.recorded_events import recorded


@pytest.fixture
def points_file(tmp_path):
    path = tmp_path / "points.csv"
    path.write_text("0,0\n0,1\n\n10,0\n10,1\n")
    return path


def test_the_points_of_the_file_are_clustered(tmp_path, points_file):
    root = tmp_path / "record"

    exit_code = main(["--points", str(points_file), "--clusters", "2", "--root", str(root)])

    assert exit_code == 0
    assert recorded(root, Assigned)[0].clusters == (0, 1, 0, 1)
    assert [len(settled.centers) for settled in recorded(root, Settled)] == [2]


def test_the_rounds_are_no_more_than_the_flag_allows(tmp_path):
    main(["--rounds", "2", "--root", str(tmp_path)])

    assert [moved.round for moved in recorded(tmp_path, CentersMoved)] == [1, 2]


def test_without_a_file_the_examples_own_points_are_clustered(tmp_path):
    main(["--root", str(tmp_path)])

    assert len(recorded(tmp_path, Assigned)[0].clusters) == len(POINTS)


@pytest.mark.parametrize(
    ("text", "message"),
    [
        ("x,y\n1,2\n", "could not convert string to float: 'x'"),
        ("1,2\n", "1 different points cannot make 3 clusters"),
        ("1" * 140_000, "field larger than field limit"),
    ],
    ids=["a-heading", "too-few-points", "too-long-a-field"],
)
def test_a_file_that_cannot_be_clustered_is_a_usage_error(tmp_path, capsys, text, message):
    path = tmp_path / "points.csv"
    path.write_text(text)

    with pytest.raises(SystemExit):
        main(["--points", str(path), "--root", str(tmp_path / "record")])

    assert message in capsys.readouterr().err


def test_a_file_that_is_not_there_is_a_usage_error(tmp_path, capsys):
    with pytest.raises(SystemExit):
        main(["--points", str(tmp_path / "missing.csv"), "--root", str(tmp_path / "record")])

    assert "missing.csv" in capsys.readouterr().err
```

### Content assertions

- `sh -c 'test "$(grep -c "^def test_" tests/examples/k_means/test_command_line.py)" -eq 5'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/examples/k_means/test_command_line.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/examples/k_means/test_command_line.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/k_means/test_command_line.py` returns 0

## observation contract

### Input fixtures

- A CSV file of four points with a blank line, a file with a heading, a file of one point, a file of one field of 140,000 digits, and a path with no file.

### Expected runtime signals

- The first `Assigned` of the four points is 0, 1, 0, 1, and the run settles with two centers.
- With `--rounds 2`, `CentersMoved` in rounds 1 and 2.

### Expected log substrings

- The three messages the test names, and `missing.csv`, on standard error.

## rules

- 10: the test is named for the module it tests.
- 12: `recorded` is the shared reader of card 101.
- 21: each test calls `main` as the command does and reads the record or the message.

## done criteria

The five tests, seven cases in all, pass.

## notes

The `csv` module refuses a field of more than 131,072 characters, its default limit, with `csv.Error`.

The four points settle as two rows and not as two columns, because the first centers are the first two points: Lloyd's algorithm finds a division that no round improves, which need not be the best one.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One file, one concept.
