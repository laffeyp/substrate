---
id: 251
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 251 — `python -m examples.fanout_review` reviews a repository

## scope

`examples/fanout_review/command_line.py` is created with the example's flags, `--repository`, `--ref` and `--quorum`, `changed_files`, which asks git for the changes, and `main()`. `examples/fanout_review/__main__.py` calls it. A new file is now reviewed whatever its name holds, and a file that is not UTF-8 no longer ends the review.

## prerequisites

- 006, 010 (create the shared command line and Responders)
- 249 (creates the stand-in reviewers and judge)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "The examples", which places programs at the edge
- `process/planning/2026-12-16-refactor-direction/pass-4/DECK-shared.md`, "What the examples call"
- `examples/fanout_review/topology.py` and `examples/fanout_review/ci_configuration.py`, as cards 248 and 249 create them
- `src/substrate/examples/fanout_review.py`, `changed_files`

## signal contract

### Emits

- no tag of the vocabulary; the events are those of `FanoutReview`

### Consumes

- the files under `context_files`

### Invariants

- git is only asked to show; nothing in the repository is written.
- A folder that is not a repository raises `subprocess.CalledProcessError`, as today.

## artifact contract

### Files created

- `examples/fanout_review/command_line.py`
- `examples/fanout_review/__main__.py`

### Files modified

- none

### Edits

**`examples/fanout_review/command_line.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The flags of the fan-out review, the changes it asks git for, and its run."""

from __future__ import annotations

import os
import subprocess
from argparse import ArgumentParser
from collections.abc import Sequence
from pathlib import Path

from examples.command_line import model_flags, run_example
from examples.responders import model_responder

from .ci_configuration import stand_in_judge, stand_in_reviewers
from .topology import FanoutReview, ReviewSubject

MAX_DIFF_CHARS = 24_000


def _new_files(repository: Path) -> list[str]:
    command = ["git", "-C", str(repository), "ls-files", "--others", "--exclude-standard", "-z"]
    listed = subprocess.run(command, capture_output=True, check=True).stdout
    return [os.fsdecode(name) for name in listed.split(b"\0") if name]


def _diff(repository: Path, ref: str) -> str:
    command = ["git", "-C", str(repository), "diff", ref]
    return subprocess.run(
        command, capture_output=True, text=True, errors="replace", check=True
    ).stdout


def _new_file_diff(repository: Path, name: str) -> str:
    command = ["git", "-C", str(repository), "diff", "--no-index", "--", "/dev/null", name]
    return subprocess.run(
        command, capture_output=True, text=True, errors="replace", check=False
    ).stdout


def changed_files(repository: Path, ref: str) -> str:
    diffs = [_diff(repository, ref)]
    diffs += [_new_file_diff(repository, name) for name in _new_files(repository)]
    changes = "\n".join(diff for diff in diffs if diff).strip()
    if not changes:
        return f"(no changes between {ref} and the working tree in {repository}, and no new files)"
    if len(changes) > MAX_DIFF_CHARS:
        note = f"[diff truncated at {MAX_DIFF_CHARS} chars — narrow the ref]"
        return f"{changes[:MAX_DIFF_CHARS]}\n\n{note}"
    return changes


def _parser() -> ArgumentParser:
    parser = ArgumentParser(
        prog="python -m examples.fanout_review",
        description="Has one reviewer for each role read a repository's changes, and a judge.",
        parents=[model_flags()],
    )
    parser.add_argument(
        "--repository", type=Path, default=Path(), help="the git repository; this folder"
    )
    parser.add_argument(
        "--ref", default="HEAD~1", help="the commit the working tree is compared with; %(default)s"
    )
    parser.add_argument(
        "--quorum",
        type=int,
        default=3,
        help="how many critiques start the judge, at most one for each role; %(default)s",
    )
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    arguments = _parser().parse_args(argv)
    changes = changed_files(arguments.repository.expanduser(), arguments.ref)
    reviewers, judge = stand_in_reviewers(), stand_in_judge()
    if arguments.model is not None:
        reviewers = {role: model_responder(arguments.model) for role in reviewers}
        judge = model_responder(arguments.model)
    review = FanoutReview(
        ReviewSubject(ref=arguments.ref, content=changes),
        reviewers=reviewers,
        judge=judge,
        quorum=arguments.quorum,
        deterministic=arguments.model is None,
    )
    return run_example(review.run(arguments.root))
```

**`examples/fanout_review/__main__.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Runs the fan-out review: `python -m examples.fanout_review --help` lists its flags."""

import sys

from .command_line import main

sys.exit(main())
```

### Content assertions

- `sh -c 'uv run --locked --extra dev --python 3.12 python -m examples.fanout_review --help | grep -q -- --repository'`

### Command exit codes

- `sh -c 'uv run --locked --extra dev --python 3.12 python -m examples.fanout_review --ref HEAD --root "$(mktemp -d)/review"'` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check examples/fanout_review` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check examples/fanout_review` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001 examples/fanout_review` returns 0
- `uv run --locked --extra dev --python 3.12 mypy examples/fanout_review` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py` returns 0

## observation contract

Card 252 observes the command and the changes it finds.

## rules

- 14: `changed_files` names its steps; showing the changed files, listing the new ones and showing one are functions of their own.
- 18: the program git is run here, at the edge, before the Topology is built and before any event loop runs.
- 19: git's failure is raised. The one call without `check` is `git diff --no-index`, which exits with 1 when the files differ, as they always do here.

## done criteria

The command reviews the repository it stands in, or the one `--repository` names.

## notes

The old code split the list of new files at every space, so git was asked for parts of a name such as `my notes.md` and the file was left out of the review. `-z` ends each name with a NUL character, which no name can hold (git documentation, `git-ls-files`, "OUTPUT"), and gives the name as it is, where git otherwise quotes a letter outside ASCII. `os.fsdecode` turns the name into text and gives back the same bytes when the file is opened.

The old code also decoded git's output strictly, so one file in another encoding, `café` in Latin-1 for instance, ended the review with a `UnicodeDecodeError`. `errors="replace"` puts a mark in the place of each byte that cannot be read, as `read_document` of card 258 does.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation is in the next card.
- [x] Two files, one concept.
