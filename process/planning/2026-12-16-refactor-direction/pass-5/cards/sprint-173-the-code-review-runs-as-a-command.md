---
id: 173
status: pending
phase: 5
pass_kind: functional
---

# Sprint 173 — the code review runs as a command

## scope

`python -m example_topologies.code_review [FILE]` reviews the text of a file, or the CI configuration's function when no file is given. Its flags `--roles`, `--slow-roles`, `--linger` and `--quorum` stand in one parent parser, `review_flags`.

## prerequisites

- 172 (writes the class)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "The example topologies"
- `example_topologies/command_line.py`, `example_topologies/responders.py`
- `example_topologies/fanout_review/command_line.py`, whose four flags these are
- `example_topologies/code_review/ci_configuration.py`, as card 172 leaves it

## signal contract

### Emits

- the events of `CodeReview`; the card declares none

### Consumes

- the files under `context_files`

### Invariants

- The four flags have the names, choices, defaults and help they have in `fanout_review`.
- Without `--model` the command calls no model.

## artifact contract

### Files created

- `example_topologies/code_review/__main__.py`
- `example_topologies/code_review/command_line.py`
- `tests/example_topologies/code_review/test_command_line.py`

### Files modified

- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, two lines of a tree (checklist F4)
- `example_topologies/README.md`, one row

### Edits

**`__main__.py`**, new:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Runs the code review as a command; its `--help` lists the flags."""

import sys

from .command_line import main

sys.exit(main())
```

**`command_line.py`**, new:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The flags of a code review, the file it reads, and its run from the command line."""

from __future__ import annotations

from argparse import ArgumentParser
from collections.abc import Sequence
from pathlib import Path

from example_topologies.command_line import model_flags, run_example
from example_topologies.responders import model_responder

from .ci_configuration import CODE, stand_in_judge, stand_in_reviewers
from .topology import DEFAULT_ROLES, CodeReview


def main(argv: Sequence[str] | None = None) -> int:
    parser = _parser()
    arguments = parser.parse_args(argv)
    try:
        code = CODE if arguments.file is None else arguments.file.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as error:
        parser.error(f"{arguments.file} cannot be read: {error}")
    reviewers, judge = stand_in_reviewers(), stand_in_judge()
    if arguments.model is not None:
        reviewers = {role: model_responder(arguments.model) for role in reviewers}
        judge = model_responder(arguments.model)
    review = CodeReview(
        code,
        responders=reviewers,
        judge=judge,
        roles=tuple(arguments.roles),
        quorum=min(arguments.quorum, len(arguments.roles)),
        slow_roles=frozenset(arguments.slow_roles),
        linger_seconds=arguments.linger,
        deterministic=arguments.model is None,
    )
    return run_example(review.run(arguments.root))


def _parser() -> ArgumentParser:
    parser = ArgumentParser(
        prog="python -m example_topologies.code_review",
        description="Has one reviewer for each role read a file, and a judge.",
        parents=[review_flags()],
    )
    parser.add_argument(
        "file", nargs="?", type=Path, help="the file to review; a function that fails if left out"
    )
    return parser


def review_flags() -> ArgumentParser:
    parser = ArgumentParser(add_help=False, parents=[model_flags()])
    parser.add_argument(
        "--roles",
        nargs="+",
        choices=DEFAULT_ROLES,
        default=DEFAULT_ROLES,
        help="who reviews; all five if left out",
    )
    parser.add_argument(
        "--slow-roles",
        nargs="+",
        choices=DEFAULT_ROLES,
        default=(),
        help="the reviewers that wait before they read",
    )
    parser.add_argument(
        "--linger",
        type=float,
        default=0.0,
        help="seconds the slow reviewers wait; %(default)s",
    )
    parser.add_argument(
        "--quorum",
        type=int,
        default=3,
        help="how many critiques start the judge, at most one for each role; %(default)s",
    )
    return parser
```

**`test_command_line.py`**, new:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that the command of the code review reads the file and keeps to the flags it is given."""

import pytest

from example_topologies.code_review import CritiquePosted, VerdictRendered
from example_topologies.code_review.command_line import main
from substrate.event.lifecycle import ProducerCancelled
from tests.support.recorded_events import recorded


def _summaries(root):
    return {critique.role: critique.summary for critique in recorded(root, CritiquePosted)}


def test_the_reviewers_read_the_file_they_are_given(tmp_path):
    (tmp_path / "one.py").write_text("x = 1\n")
    (tmp_path / "two.py").write_text("x = 2\n")

    codes = [
        main([str(tmp_path / name), "--root", str(tmp_path / name[:3])])
        for name in ("one.py", "two.py")
    ]

    assert codes == [0, 0]
    assert _summaries(tmp_path / "one") != _summaries(tmp_path / "two")


def test_only_the_roles_that_are_named_review(tmp_path):
    main(["--roles", "style", "security", "--root", str(tmp_path)])

    (verdict,) = recorded(tmp_path, VerdictRendered)
    assert set(_summaries(tmp_path)) == {"style", "security"}
    assert verdict.n_critiques == 2


def test_the_slow_reviewers_are_cancelled_after_the_verdict(tmp_path):
    main(["--slow-roles", "style", "--linger", "5", "--root", str(tmp_path)])

    cancelled = [event.producer.kind for event in recorded(tmp_path, ProducerCancelled)]
    assert cancelled == ["reviewer-style"]


def test_the_quorum_is_the_number_of_critiques_the_judge_reads(tmp_path):
    main(["--quorum", "5", "--root", str(tmp_path)])

    (verdict,) = recorded(tmp_path, VerdictRendered)
    assert verdict.n_critiques == 5


def test_a_file_that_cannot_be_read_is_a_usage_error(tmp_path, capsys):
    with pytest.raises(SystemExit) as refusal:
        main([str(tmp_path / "none.py"), "--root", str(tmp_path / "run")])

    assert refusal.value.code == 2
    assert "none.py cannot be read" in capsys.readouterr().err
    assert not (tmp_path / "run").exists()
```

The format:

```
uv run --locked --extra dev --python 3.12 ruff format example_topologies/code_review tests/example_topologies/code_review
```

**`FORM-substrate.md`**, in the tree of "The examples", under `code_review/`. Old:

```
    __init__.py
    ci_configuration.py
    topology.py
    records/
  code_synthesis/
```

New:

```
    __init__.py
    __main__.py
    ci_configuration.py
    command_line.py
    topology.py
    records/
  code_synthesis/
```

**`example_topologies/README.md`**, the table. Old:

```
| `code_synthesis` | code is checked while it is written, in a run inside another run | `--task`, `--inner-root` |
```

New:

```
| `code_review` | one reviewer for each role reads a file, and a judge decides when enough have | the file, `--roles`, `--slow-roles`, `--linger`, `--quorum` |
| `code_synthesis` | code is checked while it is written, in a run inside another run | `--task`, `--inner-root` |
```

### Content assertions

- `sh -c 'uv run --locked --extra dev --python 3.12 python -m example_topologies.code_review --help | grep -q -- "--slow-roles"'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check example_topologies/code_review tests/example_topologies/code_review` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check example_topologies/code_review tests/example_topologies/code_review` returns 0
- `uv run --locked --extra dev --python 3.12 mypy` returns 0
- `uv run --locked --extra dev --python 3.12 lint-imports` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/example_topologies/code_review/test_command_line.py tests/test_structure.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/example_topologies/test_committed_records.py tests/example_topologies/test_examples_as_commands.py -k code_review` returns 0

## observation contract

`test_examples_as_commands.py` finds the new folder by its `__main__.py`, runs the command in a process of its own, and reads its record with `substrate tail` and `substrate replay`.

## rules

- 12: `review_flags` is written once; card 174 gives it to `fanout_review`.
- 18: the file is read at the edge, and the class is handed its text.
- 19: a file that cannot be read is told to the person who named it.

## done criteria

The review runs as every example topology does, on a file.

## notes

A quorum above the number of reviewers could never be met, so the command lowers it, as `FanoutReview` does. The class takes any quorum, as the function did.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One command and its test, one concept.
