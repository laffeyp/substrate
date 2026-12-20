---
id: 299
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 299 — `python -m examples.k_means` clusters the points of a file

## scope

`examples/k_means/command_line.py` is created with the example's three flags, `--points`, `--clusters` and `--rounds`, the reading of a CSV file of points, and `main()`. `examples/k_means/__main__.py` calls it, so the example runs with `python -m examples.k_means`.

## prerequisites

- 006 (creates `run_flags` and `run_example`)
- 296 (creates `examples/k_means/topology.py`)
- 298 (creates `POINTS` in `ci_configuration.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "The examples"
- `process/planning/2026-12-16-refactor-direction/pass-4/DECK-shared.md`, "`examples/command_line.py`"
- `examples/command_line.py`, as card 006 creates it
- `examples/k_means/topology.py`, `examples/k_means/lloyd.py` and `examples/k_means/ci_configuration.py`, as cards 296, 294 and 298 create them

## signal contract

### Emits

- no tag of the vocabulary; the events are those of `KMeans`

### Consumes

- the files under `context_files`

### Invariants

- The example has no `--model`, because it calls none.

## artifact contract

### Files created

- `examples/k_means/command_line.py`
- `examples/k_means/__main__.py`

### Files modified

- none

### Edits

**`examples/k_means/command_line.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The flags of k-means, the file of its points, and its run from the command line."""

from __future__ import annotations

import csv
from argparse import ArgumentParser
from collections.abc import Sequence
from pathlib import Path

from examples.command_line import run_example, run_flags

from .ci_configuration import POINTS
from .lloyd import Point
from .topology import KMeans


def _parser() -> ArgumentParser:
    parser = ArgumentParser(
        prog="python -m examples.k_means",
        description="Divides points into clusters and records every round.",
        parents=[run_flags()],
    )
    parser.add_argument(
        "--points",
        type=Path,
        metavar="FILE",
        help="a CSV file with the coordinates of one point on each line; nine points if left out",
    )
    parser.add_argument(
        "--clusters", type=int, default=3, help="how many clusters to make; %(default)s"
    )
    parser.add_argument(
        "--rounds", type=int, default=300, help="the most rounds to take; %(default)s"
    )
    return parser


def _read_points(path: Path) -> tuple[Point, ...]:
    with path.open(newline="", encoding="utf-8") as file:
        return tuple(tuple(map(float, row)) for row in csv.reader(file) if row)


def main(argv: Sequence[str] | None = None) -> int:
    parser = _parser()
    arguments = parser.parse_args(argv)
    try:
        points = POINTS if arguments.points is None else _read_points(arguments.points)
        clustering = KMeans(points, arguments.clusters, arguments.rounds)
    except (OSError, ValueError, csv.Error) as error:
        parser.error(str(error))
    return run_example(clustering.run(arguments.root))
```

**`examples/k_means/__main__.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Runs k-means: `python -m examples.k_means --help` lists its flags."""

import sys

from .command_line import main

sys.exit(main())
```

### Content assertions

- `sh -c 'uv run --locked --extra dev --python 3.12 python -m examples.k_means --help | grep -q -- --clusters'`

### Command exit codes

- `sh -c 'uv run --locked --extra dev --python 3.12 python -m examples.k_means --clusters 2 --root "$(mktemp -d)/clusters"'` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check examples/k_means` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check examples/k_means` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001 examples/k_means` returns 0
- `uv run --locked --extra dev --python 3.12 mypy examples/k_means` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py` returns 0

## observation contract

Card 300 observes the command: the points it clusters and what it refuses.

## rules

- 12: `run_flags` and `run_example` are the shared ones; the `csv` module reads the file.
- 18: the file is read here, and the Topology is handed points.
- 19: a file that cannot be read or that the `csv` module refuses, a text that is not a number, and a clustering that cannot be made are told to the user as usage errors. `csv.Error` is neither an `OSError` nor a `ValueError`, so it is named. The file is closed by a `with`.

## done criteria

`python -m examples.k_means --points points.csv --clusters 2` clusters the points of the file into one record.

## notes

Without `--points` the example clusters the points of its CI configuration, as the word count counts the documents of its own. 300 rounds is a usual default.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation is in the next card.
- [x] Two files, one concept.
